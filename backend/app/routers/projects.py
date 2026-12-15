from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import GoogleAuth, GoogleServiceType, Project
from app.schemas import ProjectCreate, ProjectOut, ProjectUpdate
from app.schemas_phase2 import StructureImportRequest, StructureImportResponse
from app.services.cascade_delete import purge_project
from app.services.crypto_service import store_secret
from app.services.pagination import DEFAULT_LIMIT, DEFAULT_SKIP, MAX_LIMIT, fetch_page, set_page_headers
from app.services.project_targets import (
    apply_project_targets_to_auth,
    normalize_ga4_property_id,
    normalize_gsc_site_url,
)
from app.services.structure_import_service import import_site_structure
from app.seed_phase2 import ensure_project_google_setup

router = APIRouter(prefix="/projects", tags=["projects"])


@router.post("/import-structure", response_model=StructureImportResponse)
def import_project_structure(payload: StructureImportRequest, db: Session = Depends(get_db)):
    """Import an entire site architecture from CSV or JSON into a project."""
    try:
        return import_site_structure(db, payload)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al importar estructura: {str(e)}")


def _apply_payload(project: Project, payload: ProjectCreate | ProjectUpdate):
    data = payload.model_dump(exclude_unset=True)
    if "gsc_site_url" in data:
        project.gsc_site_url = normalize_gsc_site_url(data.pop("gsc_site_url"))
    if "ga4_property_id" in data:
        project.ga4_property_id = normalize_ga4_property_id(data.pop("ga4_property_id"))
    if "wp_app_password" in data:
        project.wp_app_password = store_secret(data.pop("wp_app_password"))
    for field, value in data.items():
        setattr(project, field, value)


def _sync_auth_targets(db, project: Project):
    for service in (GoogleServiceType.gsc, GoogleServiceType.ga4):
        auth = (
            db.query(GoogleAuth)
            .filter(GoogleAuth.project_id == project.id, GoogleAuth.service == service)
            .first()
        )
        if auth:
            apply_project_targets_to_auth(db, project, auth)


@router.get("", response_model=list[ProjectOut])
def list_projects(
    response: Response,
    skip: int = Query(DEFAULT_SKIP, ge=0),
    limit: int = Query(DEFAULT_LIMIT, ge=1, le=MAX_LIMIT),
    include_archived: bool = Query(False),
    db: Session = Depends(get_db),
):
    q = db.query(Project)
    if not include_archived:
        q = q.filter(Project.is_archived.is_(False))
    q = q.order_by(Project.created_at.desc())
    items, total = fetch_page(q, skip, limit)
    set_page_headers(response, total, skip, limit)
    return items


@router.post("", response_model=ProjectOut, status_code=201)
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    project = Project(name=payload.name)
    _apply_payload(project, payload)
    db.add(project)
    db.flush()
    ensure_project_google_setup(db, project)
    db.commit()
    db.refresh(project)
    return project


@router.get("/{project_id}", response_model=ProjectOut)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    return project


@router.patch("/{project_id}", response_model=ProjectOut)
def update_project(project_id: int, payload: ProjectUpdate, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    _apply_payload(project, payload)
    db.commit()
    db.refresh(project)
    _sync_auth_targets(db, project)
    return project


@router.post("/{project_id}/archive", response_model=ProjectOut)
def archive_project(project_id: int, db: Session = Depends(get_db)):
    """Hide a project from normal working views without deleting its data."""
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    project.is_archived = True
    project.archived_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(project)
    return project


@router.post("/{project_id}/restore", response_model=ProjectOut)
def restore_project(project_id: int, db: Session = Depends(get_db)):
    """Restore a previously archived project to normal working views."""
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    project.is_archived = False
    project.archived_at = None
    db.commit()
    db.refresh(project)
    return project


@router.post("/{project_id}/copy-wordpress-connection/{source_project_id}", response_model=ProjectOut)
def copy_wordpress_connection(
    project_id: int,
    source_project_id: int,
    db: Session = Depends(get_db),
):
    """Copy a saved WordPress connection without exposing its application password.

    This is intended for promoting a verified test connection to a new live
    project. The encrypted database value is copied as-is, never returned.
    """
    target = db.get(Project, project_id)
    source = db.get(Project, source_project_id)
    if not target or not source:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    if target.id == source.id:
        raise HTTPException(status_code=400, detail="El proyecto de origen y destino deben ser distintos")
    if not source.wp_url or not source.wp_username or not source.wp_app_password:
        raise HTTPException(status_code=400, detail="El proyecto de origen no tiene una conexión WordPress completa")

    target.wp_url = source.wp_url
    target.wp_username = source.wp_username
    target.wp_app_password = source.wp_app_password
    db.commit()
    db.refresh(target)
    return target


@router.delete("/{project_id}", status_code=204)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Proyecto no encontrado")
    try:
        purge_project(db, project)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="No se pudo eliminar el proyecto: quedan datos relacionados. Revisa logs.",
        ) from exc
