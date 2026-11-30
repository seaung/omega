import { get, post } from './client'
import type { Page } from './assets'

export interface UserItem {
  id: number
  username: string
  nickname: string
  email: string | null
  department_id: number | null
  status: string
  source: string
}

export interface Department {
  id: number
  name: string
  code: string
  parent_id: number | null
  path: string
  level: number
  sort: number
  is_active: boolean
}

export function listUsers(params: Record<string, unknown>) {
  return get<Page<UserItem>>('/users', params)
}

export function listDepartments() {
  return get<Department[]>('/users/orgs')
}

export function syncLdap() {
  return post<{ total: number; success: number; failed: number; errors: Array<Record<string, unknown>> }>('/users/ldap/sync')
}

export function importUsers(file: File) {
  const body = new FormData()
  body.append('file', file)
  return post<Record<string, unknown>>('/users/import', body)
}

export function createUser(payload: Record<string, unknown>) {
  return post<{ id: number; username: string }>('/users', payload)
}
