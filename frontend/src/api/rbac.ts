import { get, post } from './client'

export interface MatrixRule {
  id: number
  scene_code: string
  scene_name: string
  role_code: string
  function_codes: string[]
  data_scope: string
  org_ids: number[]
  asset_group_ids: number[]
  operation_nodes: string[]
  priority: number
  is_active: boolean
}

export interface RoleItem {
  id: number
  code: string
  name: string
  data_scope: string
  is_three_role: boolean
  three_role_code: string | null
}

export function listRoles() {
  return get<RoleItem[]>('/rbac/roles')
}

export function listMatrix(sceneCode?: string) {
  return get<MatrixRule[]>('/matrix', sceneCode ? { scene_code: sceneCode } : undefined)
}

export function saveMatrixRule(payload: Partial<MatrixRule>) {
  return post<MatrixRule>('/matrix', payload)
}

export function previewMatrix(sceneCode: string) {
  return get<Array<{ role_code: string; data_scope: string; function_codes: string[]; operation_nodes: string[] }>>(
    '/matrix/preview',
    { scene_code: sceneCode },
  )
}
