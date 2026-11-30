import { useEffect, useState } from 'react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import { Activity, CheckCircle2, ClipboardList, History } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { DataTable, type Column } from '@/components/common/DataTable'
import { WorkflowTimeline } from '@/components/common/WorkflowTimeline'
import { listTodo, completeTask, workflowHistory, type WorkflowTask } from '@/api/workflow'
import { slaReport, auditReport, type SlaItem, type AuditItem } from '@/api/reports'
import { formatDateTime } from '@/lib/utils'
import { useToast } from '@/stores/toast'
import { usePermissions } from '@/hooks/usePermissions'
import type { TimelineItem } from '@/components/common/WorkflowTimeline'

export function WorkflowReports() {
  const [todos, setTodos] = useState<WorkflowTask[]>([])
  const [selected, setSelected] = useState<WorkflowTask | null>(null)
  const [history, setHistory] = useState<TimelineItem[]>([])
  const [sla, setSla] = useState<SlaItem[]>([])
  const [audits, setAudits] = useState<AuditItem[]>([])
  const { show } = useToast()
  const { can } = usePermissions()

  const load = () => {
    listTodo(50).then(setTodos).catch((error) => console.error('加载待办失败', error))
    slaReport(30).then(setSla).catch((error) => console.error('加载 SLA 失败', error))
    if (can('audit:view')) {
      auditReport(50).then(setAudits).catch((error) => console.error('加载审计失败', error))
    }
  }

  useEffect(load, [])

  const columns: Column<WorkflowTask>[] = [
    { key: 'node_name', label: '流程节点', render: (row) => <span className="font-medium text-slate-800">{row.node_name}</span> },
    { key: 'business', label: '业务对象', render: (row) => `${row.business_type} #${row.business_id}` },
    { key: 'node_key', label: '节点编码', render: (row) => <Badge className="bg-blue-50 text-primary ring-blue-200">{row.node_key}</Badge> },
    { key: 'assignee_id', label: '处理人', render: (row) => row.assignee_id ? `#${row.assignee_id}` : '待认领' },
    { key: 'due_at', label: '截止时间', render: (row) => formatDateTime(row.due_at) },
    {
      key: 'actions',
      label: '操作',
      render: (row) => (
        <div className="flex gap-2">
          <Button size="sm" variant="outline" onClick={() => {
            setSelected(row)
            workflowHistory(row.instance_id).then(setHistory).catch((error) => console.error('加载历史失败', error))
          }}>详情</Button>
          <Button size="sm" onClick={() => {
            completeTask(row.task_id, { action: 'complete', comment: '流程报表页处理' })
              .then(() => { show('任务已完成', 'success'); load(); setSelected(null) })
              .catch((error) => console.error('完成任务失败', error))
          }}>处理</Button>
        </div>
      ),
    },
  ]

  const auditColumns: Column<AuditItem>[] = [
    { key: 'action', label: '动作', render: (row) => <Badge className="bg-slate-100 text-slate-600 ring-slate-200">{row.action}</Badge> },
    { key: 'resource_type', label: '资源' },
    { key: 'actor_name', label: '操作人' },
    { key: 'resource_name', label: '对象' },
    { key: 'created_time', label: '时间', render: (row) => formatDateTime(row.created_time) },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-semibold tracking-tight text-slate-900">流程待办与审计报表</h1>
        <p className="mt-1 text-sm text-slate-500">从待办处理到 SLA 度量、审计追溯，形成完整运营视图。</p>
      </div>

      <Card>
        <CardHeader>
          <div>
            <CardTitle>我的流程待办</CardTitle>
            <p className="mt-1 text-xs text-slate-500">仅显示当前角色具备运营节点权限的任务。</p>
          </div>
          <ClipboardList size={18} className="text-primary" />
        </CardHeader>
        <CardContent>
          <DataTable columns={columns} data={todos} rowKey={(row) => row.task_id} emptyText="暂无待办任务" />
        </CardContent>
      </Card>

      <div className="grid gap-6 xl:grid-cols-2">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>SLA 达成情况</CardTitle>
              <p className="mt-1 text-xs text-slate-500">按负责人统计近 30 天按时修复与超时数量。</p>
            </div>
            <Activity size={18} className="text-primary" />
          </CardHeader>
          <CardContent>
            <div className="h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={sla} margin={{ top: 10, right: 8, left: -20, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis dataKey="assignee_name" tick={{ fontSize: 11, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <YAxis tick={{ fontSize: 11, fill: '#64748B' }} axisLine={false} tickLine={false} />
                  <Tooltip contentStyle={{ borderRadius: 12, border: '1px solid #E2E8F0' }} />
                  <Bar dataKey="on_time" fill="#16A34A" radius={[4, 4, 0, 0]} />
                  <Bar dataKey="overdue" fill="#DC2626" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <div>
              <CardTitle>流程时间线</CardTitle>
              <p className="mt-1 text-xs text-slate-500">{selected ? `实例 #${selected.instance_id}` : '选择待办任务后查看完整流转记录'}</p>
            </div>
            <History size={18} className="text-primary" />
          </CardHeader>
          <CardContent>
            <WorkflowTimeline items={history} />
          </CardContent>
        </Card>
      </div>

      <Card>
        <CardHeader>
          <div>
            <CardTitle>审计日志</CardTitle>
            <p className="mt-1 text-xs text-slate-500">审计日志只增不改，覆盖登录、创建、派发、流转与导入导出。</p>
          </div>
          <Badge className="bg-emerald-50 text-emerald-700 ring-emerald-200"><CheckCircle2 size={12} className="mr-1" /> 只增不改</Badge>
        </CardHeader>
        <CardContent>
          <DataTable
            columns={auditColumns}
            data={audits}
            rowKey={(row) => row.id}
            emptyText={can('audit:view') ? '暂无审计记录' : '当前角色未授权查看审计日志'}
          />
        </CardContent>
      </Card>
    </div>
  )
}
