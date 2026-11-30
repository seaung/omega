import React, { createContext, useContext, useMemo, useState } from 'react'
import { ToastStack, type ToastData, type ToastKind } from '@/components/ui/toast'

interface ToastState {
  show: (message: string, kind?: ToastKind) => void
}

const ToastContext = createContext<ToastState | null>(null)

export function ToastProvider({ children }: { children: React.ReactNode }) {
  const [items, setItems] = useState<ToastData[]>([])

  const value = useMemo<ToastState>(
    () => ({
      show: (message, kind = 'info') => {
        const id = `${Date.now()}-${Math.random()}`
        setItems((current) => [...current, { id, kind, message }])
        window.setTimeout(() => setItems((current) => current.filter((item) => item.id !== id)), 3200)
      },
    }),
    [],
  )

  return (
    <ToastContext.Provider value={value}>
      {children}
      <ToastStack items={items} />
    </ToastContext.Provider>
  )
}

export function useToast() {
  const context = useContext(ToastContext)
  if (!context) throw new Error('useToast 必须在 ToastProvider 内使用')
  return context
}
