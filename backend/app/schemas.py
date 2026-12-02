from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models import (
    DraftStatus,
    IndexedStatus,
    Intent,
    Monetization,
    NicheState,
    PageState,
    PageType,
)


class OrmBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Projects ---

class ProjectCreate(BaseModel):
    name: str
    description: str | None = None
    gsc_site_url: str | None = None
    ga4_property_id: str | None = None
    wp_url: str | None = None
    wp_username: str | None = None
    wp_app_password: str | None = None


class ProjectUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    gsc_site_url: str | None = None
    ga4_property_id: str | None = None
    wp_url: str | None = None
    wp_username: str | None = None
    wp_app_password: str | None = None


class ProjectOut(OrmBase):
    id: int
    name: str
    description: str | None
    gsc_site_url: str | None
    ga4_property_id: str | None
    wp_url: str | None = None
    wp_username: str | None = None
    # wp_app_password is write-only: never returned by the API (stored encrypted at rest).
    is_archived: bool = False
    archived_at: datetime | None = None
    created_at: datetime


# --- Niches ---

class NicheCreate(BaseModel):
    project_id: int
    name: str
    topic: str | None = None
    state: NicheState = NicheState.nuevo
    monetization: Monetization = Monetization.afiliacion
    notes: str | None = None
    layout_template_text: str | None = None


class NicheUpdate(BaseModel):
    name: str | None = None
    topic: str | None = None
    state: NicheState | None = None
    monetization: Monetization | None = None
    notes: str | None = None
    layout_template_text: str | None = None


class NicheOut(OrmBase):
    id: int
    project_id: int
    name: str
    topic: str | None
    state: NicheState
    monetization: Monetization
    notes: str | None
    layout_template_text: str | None = None
    created_at: datetime


# --- Pages ---

class PageCreate(BaseModel):
    niche_id: int
    project_id: int
    parent_page_id: int | None = None
    title: str
    type: PageType
    state: PageState = PageState.borrador
    objective: str | None = None
    breadcrumb_label: str | None = None
    h1: str | None = None
    outline_json: str | None = None
    seo_title: str | None = None
    seo_description: str | None = None
    wp_category: str | None = None
    wp_tags_json: str | None = None
    content_html: str | None = None
    content_status: str = "borrador"
    brief_text: str | None = None
    schema_json: str | None = None
    export_ready: bool = False
    wordpress_post_id: int | None = None
    wordpress_url: str | None = None
    canonical_url: str | None = None
    published_at: datetime | None = None


class PageUpdate(BaseModel):
    title: str | None = None
    type: PageType | None = None
    state: PageState | None = None
    objective: str | None = None
    niche_id: int | None = None
    parent_page_id: int | None = None
    breadcrumb_label: str | None = None
    h1: str | None = None
    outline_json: str | None = None
    seo_title: str | None = None
    seo_description: str | None = None
    wp_category: str | None = None
    wp_tags_json: str | None = None
    content_html: str | None = None
    content_status: str | None = None
    brief_text: str | None = None
    schema_json: str | None = None
    export_ready: bool | None = None
    wordpress_post_id: int | None = None
    wordpress_url: str | None = None
    canonical_url: str | None = None
    published_at: datetime | None = None
    priority: int | None = None
    approval_status: str | None = None
    approved_action: str | None = None
    execution_notes: str | None = None


class PageOut(OrmBase):
    id: int
    niche_id: int
    project_id: int
    parent_page_id: int | None = None
    parent_title: str | None = None
    title: str
    type: PageType
    state: PageState
    objective: str | None = None
    breadcrumb_label: str | None = None
    h1: str | None = None
    outline_json: str | None = None
    seo_title: str | None = None
    seo_description: str | None = None
    wp_category: str | None = None
    wp_tags_json: str | None = None
    content_html: str | None = None
    content_status: str = "borrador"
    brief_text: str | None = None
    schema_json: str | None = None
    export_ready: bool = False
    wordpress_post_id: int | None = None
    wordpress_url: str | None = None
    canonical_url: str | None = None
    published_at: datetime | None = None
    priority: int | None = None
    approval_status: str | None = None
    approved_action: str | None = None
    execution_notes: str | None = None
    created_at: datetime
    # Older database rows may predate the server-side default for this field.
    # Keep those records readable while creation is normalised in the router.
    updated_at: datetime | None = None


# --- Keywords ---

class KeywordCreate(BaseModel):
    page_id: int
    niche_id: int
    project_id: int
    term: str
    intent: Intent = Intent.informacional
    note: str | None = None
    is_primary: bool = False


class KeywordUpdate(BaseModel):
    term: str | None = None
    intent: Intent | None = None
    note: str | None = None
    page_id: int | None = None
    is_primary: bool | None = None


class KeywordOut(OrmBase):
    id: int
    page_id: int
    niche_id: int
    project_id: int
    term: str
    intent: Intent
    note: str | None
    is_primary: bool = False
    created_at: datetime
    cannibalized: bool = False
    cannibalized_on: list[str] = Field(default_factory=list)


# --- Clustering & Intent ---

class AutoTagIntentRequest(BaseModel):
    project_id: int
    niche_id: int | None = None
    keyword_ids: list[int] | None = None


class AutoTagIntentResponse(BaseModel):
    updated_count: int
    informational_count: int
    commercial_count: int
    transactional_count: int


class ClusterSuggestionRequest(BaseModel):
    project_id: int
    niche_id: int | None = None
    unassigned_only: bool = False


class ClusterItemOut(BaseModel):
    cluster_id: str
    cluster_name: str
    focus_keyword: str
    secondary_keywords: list[str] = Field(default_factory=list)
    suggested_title: str
    suggested_h1: str
    suggested_type: PageType
    intent: Intent
    keyword_ids: list[int]
    existing_page_id: int | None = None
    existing_page_title: str | None = None


class ClusterSuggestionResponse(BaseModel):
    total_keywords_analyzed: int
    clusters_count: int
    clusters: list[ClusterItemOut]


class ClusterApplyItem(BaseModel):
    cluster_name: str
    focus_keyword_id: int | None = None
    keyword_ids: list[int]
    existing_page_id: int | None = None
    title: str
    h1: str | None = None
    type: PageType = PageType.TSA
    parent_page_id: int | None = None
    niche_id: int


class ClusterApplyRequest(BaseModel):
    project_id: int
    clusters: list[ClusterApplyItem]


class ClusterApplyResponse(BaseModel):
    created_pages_count: int
    updated_pages_count: int
    linked_keywords_count: int
    created_page_ids: list[int]


# --- URLs ---

class UrlCreate(BaseModel):
    page_id: int
    niche_id: int
    project_id: int
    slug: str
    indexed: IndexedStatus = IndexedStatus.pendiente
    status: str | None = None


class UrlUpdate(BaseModel):
    slug: str | None = None
    indexed: IndexedStatus | None = None
    status: str | None = None
    page_id: int | None = None


class UrlOut(OrmBase):
    id: int
    page_id: int
    niche_id: int
    project_id: int
    slug: str
    indexed: IndexedStatus
    status: str | None
    created_at: datetime


# --- Internal links ---

class InternalLinkCreate(BaseModel):
    project_id: int
    from_page_id: int
    to_page_id: int
    anchor: str | None = None


class InternalLinkUpdate(BaseModel):
    from_page_id: int | None = None
    to_page_id: int | None = None
    anchor: str | None = None


class InternalLinkOut(OrmBase):
    id: int
    project_id: int
    from_page_id: int
    to_page_id: int
    anchor: str | None
    created_at: datetime


# --- Notes ---

class NoteCreate(BaseModel):
    project_id: int
    title: str
    body: str | None = None


class NoteUpdate(BaseModel):
    title: str | None = None
    body: str | None = None


class NoteOut(OrmBase):
    id: int
    project_id: int
    title: str
    body: str | None
    created_at: datetime


# --- Content drafts ---

class ContentDraftOut(OrmBase):
    id: int
    page_id: int
    draft_body: str | None
    meta_title: str | None
    meta_description: str | None
    content_html: str | None = None
    draft_kind: str = "texto"
    source_prompt_id: int | None = None
    context_used_json: str | None = None
    model_used: str | None
    status: DraftStatus
    created_at: datetime


class GenerateContentRequest(BaseModel):
    page_id: int
    model: str = "gpt-4o-mini"


class GenerateContentResponse(BaseModel):
    draft: ContentDraftOut
    rendered: str


class MaquetarRequest(BaseModel):
    page_id: int
    draft_id: int | None = None
    custom_layout_template: str | None = None
    model: str = "gpt-4o"
    save_to_page: bool = True
    replace_existing: bool = False


class MaquetarResponse(BaseModel):
    draft: ContentDraftOut
    content_html: str
    page_updated: bool
    message: str | None = None


# --- Dashboard ---

class NicheStateCount(BaseModel):
    state: str
    count: int


class DashboardStats(BaseModel):
    projects: int
    niches: int
    pages: int
    keywords: int
    urls: int
    published_pages: int
    draft_pages: int
    scaling_niches: int
    niche_by_state: list[NicheStateCount]
    recent_pages: list[PageOut]
    orphan_pages: list[PageOut]
    cannibalized_terms: list[str]

# --- API keys (WP5) ---

class ApiKeyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    can_write: bool = True


class ApiKeyOut(OrmBase):
    id: int
    name: str
    prefix: str
    can_write: bool
    issued_at: datetime
    last_used_at: datetime | None = None
    revoked_at: datetime | None = None
