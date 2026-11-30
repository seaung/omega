import type React from 'react'
import { X } from 'lucide-react'
import { cn } from '@/lib/utils'

interface DetailDrawerProps {
  open: boolean
  title: string
  subtitle?: string
  onClose: () => void
  children: React.ReactNode
  className?: string
}

export function DetailDrawer({ open, title, subtitle, onClose, children, className }: DetailDrawerProps) {
  if (!open) return null
  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-slate-950/30 backdrop-blur-sm">
      <aside className={cn('h-full w-full max-w-xl overflow-y-auto bg-white shadow-2xl animate-fade-up', className)}>
        <div className="sticky top-0 z-10 flex items-start justify-between border-b border-slate-200 bg-white/95 px-6 py-5 backdrop-blur">
          <div>
            <h2 className="text-lg font-semibold text-slate-900">{title}</h2>
            {subtitle && <p className="mt-1 text-xs text-slate-500">{subtitle}</p>}
          </div>
          <button
            onClick={onClose}
            className="rounded-lg p-2 text-slate-400 transition hover:bg-slate-100 hover:text-slate-700"
            aria-label="关闭详情"
          >
            <X size={18} />
          </button>
        </div>
        <div className="space-y-5 p-6">{children}</div>
      </aside>
    </div>
  )
}
