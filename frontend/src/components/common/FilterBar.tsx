import type React from 'react'
import { Search } from 'lucide-react'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'

export interface FilterOption {
  label: string
  value: string
}

interface FilterBarProps {
  keyword: string
  onKeywordChange: (value: string) => void
  onSearch: () => void
  filters?: Array<{
    key: string
    label: string
    value: string
    options: FilterOption[]
    onChange: (value: string) => void
  }>
  children?: React.ReactNode
}

export function FilterBar({ keyword, onKeywordChange, onSearch, filters = [], children }: FilterBarProps) {
  return (
    <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-200/80 bg-white/70 p-3 backdrop-blur">
      <div className="relative min-w-[220px] flex-1">
        <Search size={15} className="absolute left-3 top-3 text-slate-400" />
        <Input
          value={keyword}
          onChange={(event) => onKeywordChange(event.target.value)}
          onKeyDown={(event) => event.key === 'Enter' && onSearch()}
          placeholder="输入关键词后按回车检索"
          className="pl-9"
        />
      </div>
      {filters.map((filter) => (
        <Select
          key={filter.key}
          value={filter.value}
          onChange={(event) => filter.onChange(event.target.value)}
          className="w-40"
        >
          <option value="">{filter.label}</option>
          {filter.options.map((option) => (
            <option key={option.value} value={option.value}>
              {option.label}
            </option>
          ))}
        </Select>
      ))}
      {children}
    </div>
  )
}
