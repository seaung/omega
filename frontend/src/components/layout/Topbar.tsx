import { Bell, ChevronDown, Menu, Search, ShieldCheck } from 'lucide-react'
import { useLocation, useNavigate } from 'react-router-dom'
import { Input } from '@/components/ui/input'
import { useAuth } from '@/stores/auth'

const titles: Record<string, string> = {
  '/dashboard': '安全运营工作台',
  '/matrix': '管理矩阵与权限',
  '/organization': '组织账号与三员',
  '/assets': '资产与漏洞运营',
  '/workflow': '流程待办与审计报表',
}

export function Topbar({ collapsed, onToggle }: { collapsed: boolean; onToggle: () => void }) {
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuth()
  const title = titles[location.pathname] ?? 'Omega 安全运营台'

  return (
    <header className="fixed inset-x-0 top-0 z-50 flex h-16 items-center gap-4 border-b border-white/10 bg-slate-950/95 px-5 text-white backdrop-blur-xl">
      <button
        onClick={onToggle}
        className="rounded-lg p-2 text-slate-300 transition hover:bg-white/10 hover:text-white"
        aria-label={collapsed ? '展开导航' : '收起导航'}
      >
        <Menu size={20} />
      </button>
      <div className="flex items-center gap-3">
        <div className="flex h-9 w-9 items-center justify-center rounded-xl bg-gradient-to-br from-primary to-primary-light shadow-glow">
          <ShieldCheck size={20} />
        </div>
        <div className="leading-tight">
          <div className="text-sm font-semibold tracking-wide">OMEGA · 漏洞管理运营平台</div>
          <div className="text-[11px] text-slate-400">Vulnerability Operations Console</div>
        </div>
      </div>

      <div className="ml-6 hidden max-w-md flex-1 items-center gap-2 lg:flex">
        <Search size={16} className="text-slate-500" />
        <Input
          placeholder="搜索漏洞编号、资产或账号"
          className="h-9 border-white/10 bg-white/5 text-white placeholder:text-slate-500 focus:border-primary-light"
        />
      </div>

      <div className="ml-auto flex items-center gap-3">
        <span className="hidden text-sm text-slate-300 md:block">{title}</span>
        <button className="relative rounded-lg p-2 text-slate-300 transition hover:bg-white/10 hover:text-white" aria-label="通知">
          <Bell size={18} />
          <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-red-500 animate-pulse-soft" />
        </button>
        <div className="flex items-center gap-2 rounded-xl border border-white/10 bg-white/5 px-3 py-1.5">
          <div className="flex h-7 w-7 items-center justify-center rounded-full bg-primary/90 text-xs font-semibold">
            {user?.nickname?.slice(0, 1) ?? 'O'}
          </div>
          <div className="hidden leading-tight sm:block">
            <div className="text-xs font-medium">{user?.nickname ?? '未登录'}</div>
            <div className="text-[10px] text-slate-400">{user?.roles?.[0] ?? 'anonymous'}</div>
          </div>
          <ChevronDown size={14} className="text-slate-400" />
        </div>
        <button
          onClick={() => {
            logout()
            navigate('/login')
          }}
          className="rounded-lg border border-white/10 px-3 py-1.5 text-xs text-slate-300 transition hover:bg-white/10 hover:text-white"
        >
          退出
        </button>
      </div>
    </header>
  )
}
