import { get, post } from './client'

export interface AssetGroup {
  id: number
  name: string
  code: string
  parent_id: number | null
  path: string
  level: number
  owner_dept_id: number | null
  owner_user_id: number | null
  is_active: boolean
}

export interface Asset {
  id: number
  name: string
  asset_no: string
  asset_type: string
  group_id: number | null
  ip_address: string | null
  criticality: string
  status: string
}

export interface Page<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  pages: number
}

export function listAssetGroups() {
  return get<AssetGroup[]>('/assets/groups')
}

export function listAssets(params: Record<string, unknown>) {
  return get<Page<Asset>>('/assets', params)
}

export function createAssetGroup(payload: Partial<AssetGroup>) {
  return post<AssetGroup>('/assets/groups', payload)
}

export function createAsset(payload: Partial<Asset>) {
  return post<Asset>('/assets', payload)
}
