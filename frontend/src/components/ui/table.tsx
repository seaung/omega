import React from 'react'
import { cn } from '@/lib/utils'

export function Table({ className, children, ...props }: React.TableHTMLAttributes<HTMLTableElement>) {
  return (
    <div className="table-shell overflow-x-auto">
      <table className={cn('w-full border-collapse text-sm', className)} {...props}>
        {children}
      </table>
    </div>
  )
}

export function Th({ className, children, ...props }: React.ThHTMLAttributes<HTMLTableCellElement>) {
  return (
    <th
      className={cn('bg-slate-50/90 px-4 py-3 text-left text-xs font-semibold uppercase tracking-wider text-slate-500', className)}
      {...props}
    >
      {children}
    </th>
  )
}

export function Td({ className, children, ...props }: React.TdHTMLAttributes<HTMLTableCellElement>) {
  return (
    <td className={cn('border-t border-slate-100 px-4 py-3 align-middle text-slate-700', className)} {...props}>
      {children}
    </td>
  )
}

export function Tr({ className, children, ...props }: React.HTMLAttributes<HTMLTableRowElement>) {
  return (
    <tr className={cn('transition-colors hover:bg-blue-50/40', className)} {...props}>
      {children}
    </tr>
  )
}
