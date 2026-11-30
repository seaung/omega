import { useRef } from 'react'
import { Download, UploadCloud } from 'lucide-react'
import { Button } from '@/components/ui/button'

interface ImportExportPanelProps {
  title: string
  description: string
  accept?: string
  onImport: (file: File) => void
  onExport: (format: 'csv' | 'xlsx') => void
}

export function ImportExportPanel({ title, description, accept = '.csv,.xlsx', onImport, onExport }: ImportExportPanelProps) {
  const inputRef = useRef<HTMLInputElement>(null)

  return (
    <section className="rounded-2xl border border-dashed border-slate-300 bg-slate-50/70 p-5">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h3 className="text-sm font-semibold text-slate-800">{title}</h3>
          <p className="mt-1 text-xs leading-5 text-slate-500">{description}</p>
        </div>
        <div className="flex items-center gap-2">
          <input
            ref={inputRef}
            type="file"
            accept={accept}
            className="hidden"
            onChange={(event) => {
              const file = event.target.files?.[0]
              if (file) onImport(file)
              event.target.value = ''
            }}
          />
          <Button size="sm" variant="outline" onClick={() => inputRef.current?.click()}>
            <UploadCloud size={14} /> 导入文件
          </Button>
          <Button size="sm" variant="secondary" onClick={() => onExport('csv')}>
            <Download size={14} /> CSV
          </Button>
          <Button size="sm" variant="secondary" onClick={() => onExport('xlsx')}>
            <Download size={14} /> Excel
          </Button>
        </div>
      </div>
    </section>
  )
}
