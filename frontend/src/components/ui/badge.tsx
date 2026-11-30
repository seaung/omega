import React from 'react'
import { cn } from '@/lib/utils'

export function Badge({ className, children, ...props }: React.HTMLAttributes<HTMLSpanElement>) {
  return (
    <span
      className={cn(
        'inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium ring-1 ring-inset',
        className,
      )}
      {...props}
    >
      {children}
    </span>
  )
}
