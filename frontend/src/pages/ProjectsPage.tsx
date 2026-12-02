import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../api/client'
import { Modal } from '../components/Modal'
import { useApp } from '../context/AppContext'
import { useProjects } from '../hooks/useProjects'
import type { Project } from '../types'

function fmtDate(iso: string) {
  return new Date(iso).toLocaleDateString('es-ES', { day: '2-digit', month: 'short', year: 'numeric' })
}

const emptyForm = () => ({
  name: '',
  description: '',
  gsc_site_url: '',
  ga4_property_id: '',
})

export function ProjectsPage() {
  const { setTopbarAction, toast } = useApp()
  const [showArchived, setShowArchived] = useState(false)
  const { projects: allProjects, reload } = useProjects(true)
  const projects = allProjects.filter((project) => showArchived || !project.is_archived)
  const archivedWpSources = allProjects.filter(
    (project) => project.is_archived && project.wp_url && project.wp_username,
  )
  const [editing, setEditing] = useState<Project | null>(null)
  const [open, setOpen] = useState(false)
  const [form, setForm] = useState(emptyForm())
  const [connectionSourceId, setConnectionSourceId] = useState('')

  useEffect(() => {
    setTopbarAction(
      <button
        type="button"
        className="btn btn-primary"
        onClick={() => {
          setEditing(null)
          setForm(emptyForm())
          setOpen(true)
        }}
      >
        + Nuevo proyecto
      </button>,
    )
    return () => setTopbarAction(null)
  }, [setTopbarAction])

  const openEdit = (p: Project) => {
    setEditing(p)
    setConnectionSourceId('')
    setForm({
      name: p.name,
      description: p.description || '',
      gsc_site_url: p.gsc_site_url || '',
      ga4_property_id: p.ga4_property_id || '',
    })
    setOpen(true)
  }

  const save = async () => {
    if (!form.name.trim()) return toast('El nombre es obligatorio')
    try {
      const payload = {
        name: form.name,
        description: form.description || undefined,
        gsc_site_url: form.gsc_site_url || undefined,
        ga4_property_id: form.ga4_property_id || undefined,
      }
      if (editing) await api.projects.update(editing.id, payload)
      else await api.projects.create(payload)
      setOpen(false)
      reload()
      toast('Proyecto guardado')
    } catch (e) {
      toast(e instanceof Error ? e.message : 'Error')
    }
  }

  return (
    <>
      <div className="banner">
        <strong>Un proyecto = un sitio web.</strong> Cada proyecto tiene su propia URL de Search Console y Property ID de GA4.
        Usa la URL exacta de GSC (prefijo de URL), por ejemplo <code className="mono">https://www.tusitio.com/</code>
      </div>

      <div className="card">
        <div className="row-actions" style={{ justifyContent: 'space-between', padding: '14px 16px 0' }}>
          <span className="muted">Los proyectos archivados se conservan, pero no aparecen en las vistas de trabajo.</span>
          <button type="button" className="btn btn-sm btn-ghost" onClick={() => setShowArchived(!showArchived)}>
            {showArchived ? 'Ocultar archivados' : 'Mostrar archivados'}
          </button>
        </div>
        <table>
          <thead>
            <tr>
              <th>Nombre</th>
              <th>Search Console</th>
              <th>GA4</th>
              <th>Creado</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {projects.map((p) => (
              <tr key={p.id}>
                <td>
                  <div className="t-title">{p.name} {p.is_archived && <span className="muted">(Archivado)</span>}</div>
                  <div className="t-sub">{p.description || '—'}</div>
                </td>
                <td className="mono t-sub">{p.gsc_site_url || '—'}</td>
                <td className="mono t-sub">{p.ga4_property_id || '—'}</td>
                <td className="muted">{fmtDate(p.created_at)}</td>
                <td>
                  <div className="row-actions">
                    <button type="button" className="btn btn-sm btn-ghost" onClick={() => openEdit(p)}>Editar</button>
                    <button
                      type="button"
                      className="btn btn-sm btn-ghost"
                      onClick={async () => {
                        try {
                          if (p.is_archived) {
                            await api.projects.restore(p.id)
                            toast('Proyecto restaurado')
                          } else {
                            await api.projects.archive(p.id)
                            toast('Proyecto archivado')
                          }
                          reload()
                        } catch (e) {
                          toast(e instanceof Error ? e.message : 'No se pudo actualizar el proyecto')
                        }
                      }}
                    >
                      {p.is_archived ? 'Restaurar' : 'Archivar'}
                    </button>
                    <button
                      type="button"
                      className="btn btn-sm btn-danger"
                      onClick={async () => {
                        try {
                          await api.projects.remove(p.id)
                          reload()
                          toast('Eliminado')
                        } catch (e) {
                          toast(e instanceof Error ? e.message : 'No se pudo eliminar el proyecto')
                        }
                      }}
                    >
                      Eliminar
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <Modal
        title={editing ? 'Editar proyecto' : 'Nuevo proyecto'}
        open={open}
        onClose={() => setOpen(false)}
        footer={
          <>
            <button type="button" className="btn" onClick={() => setOpen(false)}>Cancelar</button>
            <button type="button" className="btn btn-primary" onClick={save}>Guardar</button>
          </>
        }
      >
        <div className="field">
          <label>Nombre</label>
          <input value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
        </div>
        <div className="field">
          <label>Descripción</label>
          <textarea value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} />
        </div>
        <div className="field">
          <label>URL Search Console (prefijo de URL)</label>
          <input
            value={form.gsc_site_url}
            onChange={(e) => setForm({ ...form, gsc_site_url: e.target.value })}
            placeholder="https://www.tusitio.com/"
          />
          <p className="muted" style={{ fontSize: 12, marginTop: 6 }}>
            Debe coincidir exactamente con la propiedad en GSC. También acepta <code className="mono">sc-domain:ejemplo.com</code>
          </p>
        </div>
        <div className="field">
          <label>GA4 Property ID</label>
          <input
            value={form.ga4_property_id}
            onChange={(e) => setForm({ ...form, ga4_property_id: e.target.value })}
            placeholder="412345678"
          />
        </div>
        {editing && (
          <>
            <div className="field">
              <label>Conexión WordPress</label>
              {archivedWpSources.length ? (
                <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                  <select value={connectionSourceId} onChange={(event) => setConnectionSourceId(event.target.value)}>
                    <option value="">Copiar desde un proyecto archivado…</option>
                    {archivedWpSources.map((source) => (
                      <option key={source.id} value={source.id}>
                        {source.name} — {source.wp_url}
                      </option>
                    ))}
                  </select>
                  <button
                    type="button"
                    className="btn btn-sm btn-ghost"
                    disabled={!connectionSourceId}
                    onClick={async () => {
                      if (!editing || !connectionSourceId) return
                      try {
                        await api.projects.copyWordPressConnection(editing.id, Number(connectionSourceId))
                        setConnectionSourceId('')
                        reload()
                        toast('Conexión WordPress copiada de forma segura')
                      } catch (error) {
                        toast(error instanceof Error ? error.message : 'No se pudo copiar la conexión')
                      }
                    }}
                  >
                    Copiar conexión
                  </button>
                </div>
              ) : (
                <p className="muted" style={{ fontSize: 12.5 }}>No hay conexiones archivadas disponibles.</p>
              )}
              <p className="muted" style={{ fontSize: 12, marginTop: 6 }}>
                Copia URL, usuario y contraseña de aplicación sin mostrar la contraseña.
              </p>
            </div>
            <p className="muted" style={{ fontSize: 12.5 }}>
              Tras guardar, ve a <Link to="/integrations">Integraciones Google</Link> para conectar OAuth de este proyecto.
            </p>
          </>
        )}
      </Modal>
    </>
  )
}
