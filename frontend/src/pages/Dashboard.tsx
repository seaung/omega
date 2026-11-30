import { useEffect, useState } from 'react'
import { Area, AreaChart, CartesianGrid, Cell, Pie, PieChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { AlertTriangle, CheckCircle2, Clock3, ListChecks, ShieldAlert, TrendingUp } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { dashboard, severityDistribution, type DashboardSummary, type SeverityPoint } from '@/api/reports'
import { listTodo, completeTask, type WorkflowTask } from '@/api/workflow'
import { useToast } from '@/stores/toast'

const trend = [
  { day: '周一', value: 28 },
  { day: '周二', value: 35 },
  { day: '周三', value: 31 },
  { day: '周四', value: 46 },
  { day: '周五', value: 39 },
  { day: '周六', value: 24 },
  { day: '周日', value: 18 },
]

const pieColors: Record<string, string> = {
  critical: '#DC2626',
  high: '#F59E0B',
  medium: '#1668DC',
  low: '#16A34A',
  info: '#94A3B8',
}

export function Dashboard() {
  const [summary, setSummary] = useState<DashboardSummary | null>(null)
  const [severity, setSeverity] = useState<SeverityPoint[]>([])
  const [todos, setTodos] = useState<WorkflowTask[]>([])
  const { show } = useToast()

  useEffect(() => {
    dashboard().then(setSummary).catch((error) => console.error('加载看板失败', error))
    severityDistribution().then(setSeverity).catch((error) => console.error('加载严重度分布失败', error))
    listTodo(8).then(setTodos).catch((error) => console.error('加载待办失败', error))
  }, [])

  const metrics = [
    { label: '漏洞总量', value: summary?.total_vulnerabilities ?? 0, icon: ShieldAlert, tone: 'from-blue-500 to-sky-400' },
    { label: '待收敛漏洞', value: summary?.open_vulnerabilities ?? 0, icon: AlertTriangle, tone: 'from-amber-500 to-orange-400' },
    { label: '严重漏洞', value: summary?.critical_count ?? 0, icon: TrendingUp, tone: 'from-red-600 to-rose-400' },
    { label: '超时未修复', value: summary?.overdue_count ?? 0, icon: Clock3, tone: 'from-violet-600 to-fuchsia-400' },
  ]

  const refreshTodos = () => {
    listTodo(8).then(setTodos).catch((error) => console.error('刷新待办失败', error))
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">安全运营工作台</h1>
          <p className="mt-1 text-sm text-slate-500">实时掌握漏洞风险、待办任务与组织收敛态势。</p>
        </div>
        <Badge className="bg-emerald-50 text-emerald-700 ring-emerald-200">数据每 5 分钟自动刷新</Badge>
      </div>

      <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => {
          const Icon = metric.icon
          return (
            <Card key={metric.label} className="relative overflow-hidden">
              <div className={`absolute -right-8 -top-8 h-24 w-24 rounded-full bg-gradient-to-br opacity-20 ${metric.tone}`} />
              <div className="flex items-start justify-between">
                <div>
                  <div className="metric-label">{metric.label}</div>
                  <div className="mt-2 text-3xl font-semibold tracking-tight text-slate-900">{metric.value}</div>
                </div>
                <div className={`rounded-xl bg-gradient-to-br p-2.5 text-white shadow-glow ${metric.tone}`}>
                  <Icon size={18} />
                </div>
              </div>
              <div className="mt-3 text-xs text-slate-400">较上周同期持续监测</div>
            </Card>
          )
        })}
      </div>

      <div className="grid gap-6 xl:grid-cols-3">
        <Card className="xl:col-span-2">
          <CardHeader>
            <div>
              <CardTitle>漏洞发现趋势</CardTitle>
              <p className="mt-1 text-xs text-slate-500">最近 7 天新增漏洞数量与收敛节奏</p>
            </div>
            <Badge className="bg-blue-50 text-primary ring-blue-200">周环比 +12%</Badge>
          </CardHeader>
          <CardContent>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={trend} margin={{ top: 10, right: 8, left: -20, bottom: 0 }}>
                  <defs>
                    <linearGradient id="trendFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stopColor="#1668DC" stopOpacity={0.35} />
                      <stop offset="100%" stopColor="#1668DC" stopOpacity={0} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="day" tick={{ fontSize: 12, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 12, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ borderRadius: 12, border: '1px solid #E2E8F0' }} />
                  <Area type="monotone" dataKey="value" stroke="#1668DC" strokeWidth={2} fill="url(#trendFill)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div>
              <CardTitle>严重度分布</CardTitle>
              <p className="mt-1 text-xs text-slate-500">按 CVSS 与业务影响综合定级</p>
            </div>
          </CardHeader>
          <CardContent>
            <div className="h-52 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={severity} dataKey="value" nameKey="label" innerRadius={50} outerRadius={80} paddingAngle={3}>
                    {severity.map((item) => (
                      <Cell key={item.label} fill={pieColors[item.label] ?? '#94A3B8'} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="grid grid-cols-2 gap-2 pt-2">
              {severity.map((item) => (
                <div key={item.label} className="flex items-center justify-between rounded-lg bg-slate-50 px-3 py-2 text-xs">
                  <span className="flex items-center gap-2 text-slate-600">
                    <span className="h-2 w-2 rounded-full" style={{ background: pieColors[item.label] }} />
                    {item.label.toUpperCase()}
                  </span>
                  <span className="font-semibold text-slate-800">{item.value}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <div>
            <CardTitle>我的紧急待办</CardTitle>
            <p className="mt-1 text-xs text-slate-500">仅展示当前角色有运营权限的节点任务</p>
          </div>
          <Button size="sm" variant="outline" onClick={refreshTodos}>
            刷新
          </Button>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {todos.length === 0 && (
              <div className="flex items-center gap-3 rounded-xl bg-emerald-50 px-4 py-6 text-sm text-emerald-700">
                <CheckCircle2 size={18} /> 当前没有待处理的流程任务
              </div>
            )}
            {todos.map((task) => (
              <div
                key={task.task_id}
                className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white px-4 py-3 transition hover:border-primary/40 hover:shadow-glow"
              >
                <div className="flex items-center gap-3">
                  <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-50 text-primary">
                    <ListChecks size={17} />
                  </div>
                  <div>
                    <div className="text-sm font-medium text-slate-800">
                      {task.business_type === 'vulnerability' ? '漏洞' : '业务'} #{task.business_id} · {task.node_name}
                    </div>
                    <div className="text-xs text-slate-500">节点 {task.node_key} · 流程实例 {task.instance_id}</div>
                  </div>
                </div>
                <Button
                  size="sm"
                  onClick={() => {
                    completeTask(task.task_id, { action: 'complete', comment: '工作台快速处理' })
                      .then(() => {
                        show('任务已提交，流程已推进', 'success')
                        refreshTodos()
                      })
                      .catch((error) => console.error('处理任务失败', error))
                  }}
                >
                  立即处理
                </Button>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
