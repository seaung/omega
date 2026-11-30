import { CheckCircle2, Info, XCircle } from 'lucide-react'

export type ToastKind = 'success' | 'error' | 'info'

export interface ToastData {
  id: string
  kind: ToastKind
  message: string
}

const icons = {
  success: CheckCircle2,
  error: XCircle,
  info: Info,
}

const styles = {
  success: 'border-emerald-200 bg-emerald-50 text-emerald-800',
  error: 'border-red-200 bg-red-50 text-red-800',
  info: 'border-sky-200 bg-sky-50 text-sky-800',
}

export function ToastStack({ items }: { items: ToastData[] }) {
  return (
    <div className="fixed bottom-6 right-6 z-[60] flex w-80 flex-col gap-2">
      {items.map((item) => {
        const Icon = icons[item.kind]
        return (
          <div
            key={item.id}
            className={`flex items-start gap-2 rounded-xl border px-4 py-3 text-sm shadow-lg animate-fade-up ${styles[item.kind]}`}
          >
            <Icon size={16} className="mt-0.5 shrink-0" />
            <span>{item.message}</span>
          </div>
        )
      })}
    </div>
  )
}
