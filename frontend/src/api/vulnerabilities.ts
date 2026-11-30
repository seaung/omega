import { get, post } from './client'
import type { Page } from './assets'

export interface Vulnerability {
  id: number
  vuln_no: string
  title: string
  severity: string
  status: string
  asset_id: number | null
  asset: { id: number; name: string; asset_no: string; ip_address: string | null } | null
  cve_id: string | null
  cvss_score: number | null
  assignee_id: number | null
  fix_deadline: string | null
  workflow_instance_id: number | null
  created_time: string | null
}

export function listVulnerabilities(params: Record<string, unknown>) {
  return get<Page<Vulnerability>>('/vulnerabilities', params)
}

export function createVulnerability(payload: Partial<Vulnerability>) {
  return post<Vulnerability>('/vulnerabilities', payload)
}

export function transitionVulnerability(id: number, payload: { action: string; comment?: string; assignee_id?: number; variables?: Record<string, unknown> }) {
  return post<{ vulnerability_id: number; status: string; next_node: string }>(`/vulnerabilities/${id}/transition`, payload)
}

export function assignVulnerability(id: number, payload: { assignee_id: number; due_at?: string; note?: string }) {
  return post<{ id: number; assignee_id: number }>(`/vulnerabilities/${id}/assign`, payload)
}

export function vulnerabilityHistory(id: number) {
  return get<Array<{ id: number; from_status: string; to_status: string; node_key: string; action: string; operator_id: number | null; comment: string | null; created_time: string }>>(
    `/vulnerabilities/${id}/history`,
  )
}

export function vulnerabilityAssignments(id: number) {
  return get<Array<{ id: number; assignee_id: number; status: string; due_at: string | null }>>(
    `/vulnerabilities/${id}/assignments`,
  )
}
