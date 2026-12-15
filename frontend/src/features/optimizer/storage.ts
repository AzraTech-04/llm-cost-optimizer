import { createEmptyWorkload, isWorkloadInput } from './workload-form'
import type { WorkloadInput } from './types'

export const WORKLOAD_STORAGE_KEY = 'tokenwise.optimizer.workloads.v1'

function browserStorage(): Storage | null {
  if (typeof window === 'undefined') return null
  try {
    return window.localStorage
  } catch {
    return null
  }
}

export function loadWorkloads(storage: Pick<Storage, 'getItem'> | null = browserStorage()): WorkloadInput[] {
  if (!storage) return [createEmptyWorkload()]
  try {
    const saved = storage.getItem(WORKLOAD_STORAGE_KEY)
    if (!saved) return [createEmptyWorkload()]
    const parsed: unknown = JSON.parse(saved)
    if (Array.isArray(parsed) && parsed.length > 0 && parsed.every(isWorkloadInput)) {
      const ids = parsed.map((workload) => workload.id)
      if (ids.every(Boolean) && new Set(ids).size === ids.length) return parsed
    }
  } catch {
    // Invalid or unavailable local data falls back to a clean form.
  }
  return [createEmptyWorkload()]
}

export function saveWorkloads(workloads: WorkloadInput[], storage: Pick<Storage, 'setItem'> | null = browserStorage()): boolean {
  if (!storage) return false
  try {
    storage.setItem(WORKLOAD_STORAGE_KEY, JSON.stringify(workloads))
    return true
  } catch {
    return false
  }
}
