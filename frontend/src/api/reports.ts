import { get } from './client'

export interface DashboardSummary {
  total_vulnerabilities: number
  open_vulnerabilities: number
  critical_count: number
  high_count: number
  overdue_count: number
  pending_tasks: number
  closed_this_month: number
}

export interface SeverityPoint {
  label: string
  value: number
}

export interface SlaItem {
  assignee_id: number | null
  assignee_name: string
  total: number
  on_time: number
  overdue: number
  on_time_rate: number
}

export interface AuditItem {
  id: number
  action: string
  resource_type: string
  actor_name: string
  resource_name: string | null
  created_time: string | null
}

export function dashboard() {
  return get<DashboardSummary>('/reports/dashboard')
}

export function severityDistribution() {
  return get<SeverityPoint[]>('/reports/severity')
}

export function slaReport(days = 30) {
  return get<SlaItem[]>('/reports/sla', { days })
}

export function auditReport(limit = 100) {
  return get<AuditItem[]>('/reports/audits', { limit })
}
