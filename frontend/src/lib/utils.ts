import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatDateTime(value?: string | null) {
  if (!value) return '—'
  return new Date(value).toLocaleString('zh-CN', {
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  })
}

export function severityColor(severity: string) {
  const map: Record<string, string> = {
    critical: 'bg-red-50 text-red-700 ring-red-200',
    high: 'bg-orange-50 text-orange-700 ring-orange-200',
    medium: 'bg-amber-50 text-amber-700 ring-amber-200',
    low: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
    info: 'bg-sky-50 text-sky-700 ring-sky-200',
  }
  return map[severity] ?? 'bg-slate-50 text-slate-600 ring-slate-200'
}

export function statusColor(status: string) {
  if (status.includes('closed') || status.includes('archived')) return 'bg-emerald-50 text-emerald-700'
  if (status.includes('fix')) return 'bg-blue-50 text-blue-700'
  if (status.includes('assign') || status.includes('confirm')) return 'bg-violet-50 text-violet-700'
  return 'bg-amber-50 text-amber-700'
}
