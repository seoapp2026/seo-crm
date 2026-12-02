import { useCallback, useEffect, useState } from 'react'
import { api } from '../api/client'
import type { Project } from '../types'

export function useProjects(includeArchived = false) {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)

  const reload = useCallback(async () => {
    setLoading(true)
    try {
      setProjects(await api.projects.list(includeArchived))
    } finally {
      setLoading(false)
    }
  }, [includeArchived])

  useEffect(() => {
    reload()
  }, [reload])

  return { projects, loading, reload }
}
