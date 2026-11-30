import { Check, Circle } from 'lucide-react'
import { formatDateTime } from '@/lib/utils'

export interface TimelineItem {
  id: number
  node_key: string
  action: string
  operator_id: number | null
  comment: string | null
  created_time?: string | null
}

export function WorkflowTimeline({ items }: { items: TimelineItem[] }) {
  if (items.length === 0) {
    return <div className="rounded-xl bg-slate-50 px-4 py-8 text-center text-sm text-slate-400">暂无流转记录</div>
  }
  return (
    <ol className="relative space-y-4 border-l border-slate-200 pl-5">
      {items.map((item, index) => (
        <li key={item.id} className="relative">
          <span
            className={`absolute -left-[27px] top-0 flex h-6 w-6 items-center justify-center rounded-full ring-4 ring-white ${
              index === 0 ? 'bg-primary text-white' : 'bg-slate-100 text-slate-500'
            }`}
          >
            {index === 0 ? <Check size={13} /> : <Circle size={10} />}
          </span>
          <div className="rounded-xl border border-slate-200 bg-white p-3">
            <div className="flex items-center justify-between gap-3">
              <span className="text-sm font-medium text-slate-800">{item.node_key}</span>
              <span className="text-[11px] text-slate-400">{formatDateTime(item.created_time)}</span>
            </div>
            <div className="mt-1 text-xs text-slate-500">
              操作：{item.action} · 操作人：{item.operator_id ?? '系统'}
            </div>
            {item.comment && <p className="mt-2 text-xs leading-5 text-slate-600">{item.comment}</p>}
          </div>
        </li>
      ))}
    </ol>
  )
}
