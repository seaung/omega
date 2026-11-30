import type React from 'react'
import { Table, Td, Th, Tr } from '@/components/ui/table'
import { Button } from '@/components/ui/button'

export interface Column<T> {
  key: string
  label: string
  render?: (row: T) => React.ReactNode
  className?: string
}

interface DataTableProps<T> {
  columns: Column<T>[]
  data: T[]
  rowKey: (row: T) => string | number
  page?: number
  pageSize?: number
  total?: number
  onPageChange?: (page: number) => void
  emptyText?: string
}

export function DataTable<T>({
  columns,
  data,
  rowKey,
  page = 1,
  pageSize = 20,
  total = 0,
  onPageChange,
  emptyText = '暂无数据',
}: DataTableProps<T>) {
  const pages = Math.max(1, Math.ceil(total / pageSize))
  return (
    <div className="space-y-3">
      <Table>
        <thead>
          <tr>
            {columns.map((column) => (
              <Th key={column.key} className={column.className}>
                {column.label}
              </Th>
            ))}
          </tr>
        </thead>
        <tbody>
          {data.length === 0 ? (
            <tr>
              <Td className="py-10 text-center text-slate-400" colSpan={columns.length}>
                {emptyText}
              </Td>
            </tr>
          ) : (
            data.map((row) => (
              <Tr key={rowKey(row)}>
                {columns.map((column) => (
                  <Td key={column.key} className={column.className}>
                    {column.render ? column.render(row) : String((row as Record<string, unknown>)[column.key] ?? '—')}
                  </Td>
                ))}
              </Tr>
            ))
          )}
        </tbody>
      </Table>
      {onPageChange && (
        <div className="flex items-center justify-between text-xs text-slate-500">
          <span>共 {total} 条 · 第 {page} / {pages} 页</span>
          <div className="flex gap-2">
            <Button size="sm" variant="outline" disabled={page <= 1} onClick={() => onPageChange(page - 1)}>
              上一页
            </Button>
            <Button size="sm" variant="outline" disabled={page >= pages} onClick={() => onPageChange(page + 1)}>
              下一页
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}
