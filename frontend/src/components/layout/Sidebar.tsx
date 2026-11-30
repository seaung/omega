import { NavLink } from 'react-router-dom'
import {
  Activity,
  Grid2X2,
  LayoutDashboard,
  ShieldCheck,
  UsersRound,
} from 'lucide-react'
import { cn } from '@/lib/utils'
import { usePermissions } from '@/hooks/usePermissions'

const items = [
  { path: '/dashboard', label: '工作台', icon: LayoutDashboard, permission: 'report:view' },
  { path: '/matrix', label: '管理矩阵', icon: Grid2X2, permission: 'matrix:view' },
  { path: '/organization', label: '组织账号', icon: UsersRound, permission: 'user:view' },
  { path: '/assets', label: '资产漏洞', icon: ShieldCheck, permission: 'vuln:view' },
  { path: '/workflow', label: '流程报表', icon: Activity, permission: 'workflow:view' },
]

export function Sidebar({ collapsed }: { collapsed: boolean }) {
  const { can } = usePermissions()
  const visible = items.filter((item) => can(item.permission) || item.path === '/dashboard')

  return (
    <aside
      className={`fixed left-0 top-0 z-40 flex h-screen flex-col border-r border-white/5 bg-gradient-to-b from-slate-950 via-slate-900 to-slate-950 pt-[76px] transition-all duration-300 ${
        collapsed ? 'w-[76px]' : 'w-[248px]'
      }`}
    >
      <nav className="flex flex-1 flex-col gap-2 px-3 py-6">
        {visible.map((item) => {
          const Icon = item.icon
          return (
            <NavLink
              key={item.path}
              to={item.path}
              title={item.label}
              className={({ isActive }) => cn('nav-item', isActive && 'nav-item-active', collapsed && 'justify-center px-2')}
            >
              <Icon size={18} className="shrink-0" />
              {!collapsed && <span>{item.label}</span>}
            </NavLink>
          )
        })}
      </nav>
      {!collapsed && (
        <div className="mx-3 mb-6 rounded-xl border border-white/10 bg-white/5 p-4 text-xs leading-5 text-slate-400">
          <div className="mb-1 font-semibold text-white">数据边界提示</div>
          权限规则已下推至查询层，外包账号仅可见已分配漏洞，资产详情自动脱敏。
        </div>
      )}
    </aside>
  )
}
