import { CircleDot, Database, LockKeyhole, Workflow } from 'lucide-react'
import { usePermissions } from '@/hooks/usePermissions'

const scopeLabels: Record<string, string> = {
  all: '全局视图',
  org_tree: '组织树视图',
  org_self: '本组织视图',
  asset_group: '资产组视图',
  assigned_only: '仅分配漏洞',
}

export function Statusbar() {
  const { dataScope, isThreeRole, threeRoleCode } = usePermissions()

  return (
    <footer className="fixed inset-x-0 bottom-0 z-40 flex h-9 items-center gap-5 border-t border-slate-200 bg-white/90 px-6 text-[11px] text-slate-500 backdrop-blur-xl">
      <span className="flex items-center gap-1.5">
        <CircleDot size={12} className="text-emerald-500" /> 服务运行正常
      </span>
      <span className="flex items-center gap-1.5">
        <Database size={12} className="text-primary" /> PostgreSQL / Redis 已连接
      </span>
      <span className="flex items-center gap-1.5">
        <LockKeyhole size={12} className="text-violet-500" /> 数据范围：{scopeLabels[dataScope] ?? dataScope}
      </span>
      {isThreeRole && (
        <span className="flex items-center gap-1.5 text-amber-600">
          <Workflow size={12} /> 三员身份：{threeRoleCode}
        </span>
      )}
      <span className="ml-auto">Omega v1.0 · 等保三级权限模型</span>
    </footer>
  )
}
