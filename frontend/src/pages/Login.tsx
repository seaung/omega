import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { LockKeyhole, ShieldCheck, UserRound } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { useAuth } from '@/stores/auth'
import { useToast } from '@/stores/toast'

export function Login() {
  const [username, setUsername] = useState('security_admin')
  const [password, setPassword] = useState('ChangeMe123!')
  const [useLdap, setUseLdap] = useState(false)
  const [loading, setLoading] = useState(false)
  const { login } = useAuth()
  const { show } = useToast()
  const navigate = useNavigate()

  const submit = () => {
    setLoading(true)
    login(username, password, useLdap)
      .then(() => {
        show('登录成功，已进入安全运营工作台', 'success')
        navigate('/dashboard')
      })
      .catch((error) => {
        console.error('登录失败', error)
        show('登录失败，请检查账号、密码或 LDAP 配置', 'error')
      })
      .finally(() => setLoading(false))
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-950 p-6">
      <div className="grid w-full max-w-4xl overflow-hidden rounded-3xl bg-white shadow-2xl lg:grid-cols-2">
        <div className="relative hidden flex-col justify-between bg-gradient-to-br from-slate-950 via-slate-900 to-primary-dark p-10 text-white lg:flex">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-gradient-to-br from-primary to-primary-light shadow-glow">
              <ShieldCheck size={24} />
            </div>
            <div>
              <div className="text-lg font-semibold">OMEGA</div>
              <div className="text-xs text-slate-400">漏洞管理运营平台</div>
            </div>
          </div>
          <div className="space-y-5">
            <h1 className="text-3xl font-semibold leading-snug">
              把漏洞风险
              <br />
              收敛在可追溯的闭环里
            </h1>
            <p className="max-w-sm text-sm leading-7 text-slate-300">
              组织、角色、权限与流程统一编排。管理人员看全局，监管人员看趋势，业务角色按边界参与修复，外包账号仅访问被分配的任务。
            </p>
            <div className="grid grid-cols-3 gap-3 pt-2">
              {[
                ['三员分立', '等保合规'],
                ['管理矩阵', '权责清晰'],
                ['流程闭环', '全程留痕'],
              ].map(([title, desc]) => (
                <div key={title} className="rounded-xl border border-white/10 bg-white/5 p-3">
                  <div className="text-sm font-semibold">{title}</div>
                  <div className="mt-1 text-[11px] text-slate-400">{desc}</div>
                </div>
              ))}
            </div>
          </div>
          <div className="text-xs text-slate-500"> Omega Security Operations · v1.0 </div>
        </div>

        <div className="flex flex-col justify-center p-10">
          <h2 className="text-2xl font-semibold text-slate-900">登录运营平台</h2>
          <p className="mt-2 text-sm text-slate-500">请使用组织统一账号登录，登录行为将被审计记录。</p>

          <div className="mt-8 space-y-4">
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-slate-600">账号</span>
              <div className="relative">
                <UserRound size={16} className="absolute left-3 top-3 text-slate-400" />
                <Input
                  value={username}
                  onChange={(event) => setUsername(event.target.value)}
                  className="pl-9"
                  placeholder="请输入账号"
                />
              </div>
            </label>
            <label className="block">
              <span className="mb-1.5 block text-xs font-medium text-slate-600">密码</span>
              <div className="relative">
                <LockKeyhole size={16} className="absolute left-3 top-3 text-slate-400" />
                <Input
                  type="password"
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  className="pl-9"
                  placeholder="请输入密码"
                />
              </div>
            </label>
            <label className="flex items-center gap-2 text-xs text-slate-500">
              <input
                type="checkbox"
                checked={useLdap}
                onChange={(event) => setUseLdap(event.target.checked)}
                className="h-4 w-4 rounded border-slate-300 accent-primary"
              />
              使用 LDAP 目录认证
            </label>
            <Button onClick={submit} disabled={loading} className="w-full py-2.5">
              {loading ? '正在认证…' : '安全登录'}
            </Button>
          </div>

          <div className="mt-8 rounded-xl bg-slate-50 p-4 text-xs leading-6 text-slate-500">
            首次部署请使用命令行执行 <code className="rounded bg-slate-200 px-1 py-0.5">python cli.py seed</code> 初始化角色与管理矩阵，再通过 <code className="rounded bg-slate-200 px-1 py-0.5">create-admin</code> 创建三员账号。
          </div>
        </div>
      </div>
    </div>
  )
}
