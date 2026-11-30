import { useEffect, useState } from 'react'
import { FolderTree, Plus, Send, ShieldAlert } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'
import { Dialog } from '@/components/ui/dialog'
import { DataTable, type Column } from '@/components/common/DataTable'
import { FilterBar } from '@/components/common/FilterBar'
import { DetailDrawer } from '@/components/common/DetailDrawer'
import { ImportExportPanel } from '@/components/common/ImportExportPanel'
import { WorkflowTimeline } from '@/components/common/WorkflowTimeline'
import { listAssetGroups } from '@/api/assets'
import {
  listVulnerabilities,
  createVulnerability,
  transitionVulnerability,
  assignVulnerability,
  vulnerabilityHistory,
  type Vulnerability,
} from '@/api/vulnerabilities'
import { severityColor, statusColor, formatDateTime } from '@/lib/utils'
import { usePermissions } from '@/hooks/usePermissions'
import { useToast } from '@/stores/toast'
import type { TimelineItem } from '@/components/common/WorkflowTimeline'

export function AssetsVulnerabilities() {
  const [groups, setGroups] = useState<Array<{ id: number; name: string; code: string; level: number }>>([])
  const [rows, setRows] = useState<Vulnerability[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [keyword, setKeyword] = useState('')
  const [severity, setSeverity] = useState('')
  const [status, setStatus] = useState('')
  const [selected, setSelected] = useState<Vulnerability | null>(null)
  const [history, setHistory] = useState<TimelineItem[]>([])
  const [assignOpen, setAssignOpen] = useState(false)
  const [createOpen, setCreateOpen] = useState(false)
  const [assigneeId, setAssigneeId] = useState('')
  const [createForm, setCreateForm] = useState({ vuln_no: '', title: '', severity: 'high', asset_id: '' })
  const { canNode, can } = usePermissions()
  const { show } = useToast()

  const load = () => {
    listVulnerabilities({ page, page_size: 10, keyword, severity, status })
      .then((response) => { setRows(response.items); setTotal(response.total) })
      .catch((error) => console.error('加载漏洞失败', error))
  }

  useEffect(() => {
    listAssetGroups().then(setGroups).catch((error) => console.error('加载资产组失败', error))
  }, [])
  useEffect(load, [page, severity, status])

  const openDetail = (row: Vulnerability) => {
    setSelected(row)
    vulnerabilityHistory(row.id)
      .then(setHistory)
      .catch((error) => console.error('加载流转历史失败', error))
  }

  const columns: Column<Vulnerability>[] = [
    { key: 'vuln_no', label: '漏洞编号', render: (row) => <button onClick={() => openDetail(row)} className="font-medium text-primary hover:underline">{row.vuln_no}</button> },
    { key: 'title', label: '标题', render: (row) => <div className="max-w-xs truncate" title={row.title}>{row.title}</div> },
    { key: 'severity', label: '严重度', render: (row) => <Badge className={`ring-1 ring-inset ${severityColor(row.severity)}`}>{row.severity.toUpperCase()}</Badge> },
    { key: 'status', label: '状态', render: (row) => <Badge className={statusColor(row.status)}>{row.status}</Badge> },
    { key: 'asset', label: '资产', render: (row) => row.asset?.name ?? (row.asset_id ? `资产 #${row.asset_id}` : '未关联') },
    { key: 'cve_id', label: 'CVE', render: (row) => row.cve_id ?? '—' },
    { key: 'created_time', label: '发现时间', render: (row) => formatDateTime(row.created_time) },
  ]

  const doTransition = (action: string) => {
    if (!selected) return
    transitionVulnerability(selected.id, { action, comment: `${action} 操作由运营台提交` })
      .then((result) => {
        show(`流程已推进至 ${result.next_node || '归档'}`, 'success')
        setSelected(null)
        load()
      })
      .catch((error) => console.error('流转失败', error))
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">资产与漏洞运营</h1>
          <p className="mt-1 text-sm text-slate-500">按组织、资产组和数据权限查看漏洞，驱动派发、修复、复测与归档。</p>
        </div>
        <Button disabled={!can('vuln:view')} onClick={() => setCreateOpen(true)}>
          <Plus size={14} /> 登记漏洞
        </Button>
      </div>

      <div className="grid gap-6 xl:grid-cols-[240px_1fr]">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>资产组</CardTitle>
              <p className="mt-1 text-xs text-slate-500">按负责人与组织边界过滤</p>
            </div>
            <FolderTree size={18} className="text-primary" />
          </CardHeader>
          <CardContent>
            <div className="space-y-1">
              <button className="w-full rounded-lg bg-primary/10 px-3 py-2 text-left text-sm font-medium text-primary">全部资产组</button>
              {groups.map((group) => (
                <button
                  key={group.id}
                  className="w-full rounded-lg px-3 py-2 text-left text-sm text-slate-600 transition hover:bg-slate-50"
                  style={{ paddingLeft: `${12 + group.level * 14}px` }}
                >
                  {group.name}
                </button>
              ))}
            </div>
            <div className="mt-5 rounded-xl bg-slate-50 p-3 text-xs leading-5 text-slate-500">
              外包账号的数据权限为“仅分配漏洞”，资产详情与同资产其他漏洞不会被返回。
            </div>
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <div>
                <CardTitle>漏洞清单</CardTitle>
                <p className="mt-1 text-xs text-slate-500">共 {total} 条，按数据权限下推查询。</p>
              </div>
              <ShieldAlert size={18} className="text-primary" />
            </CardHeader>
            <CardContent>
              <FilterBar
                keyword={keyword}
                onKeywordChange={setKeyword}
                onSearch={() => { setPage(1); load() }}
                filters={[
                  { key: 'severity', value: severity, label: '全部严重度', onChange: (value) => { setSeverity(value); setPage(1) }, options: [
                    { label: '严重', value: 'critical' }, { label: '高危', value: 'high' }, { label: '中危', value: 'medium' }, { label: '低危', value: 'low' },
                  ] },
                  { key: 'status', value: status, label: '全部状态', onChange: (value) => { setStatus(value); setPage(1) }, options: [
                    { label: '待定级', value: 'discovered' }, { label: '待派发', value: 'triaged' }, { label: '修复中', value: 'fixing' }, { label: '待复测', value: 'fixed' }, { label: '已关闭', value: 'closed' },
                  ] },
                ]}
              />
              <div className="mt-4">
                <DataTable columns={columns} data={rows} rowKey={(row) => row.id} page={page} pageSize={10} total={total} onPageChange={setPage} emptyText="当前范围内暂无漏洞记录" />
              </div>
            </CardContent>
          </Card>

          <ImportExportPanel
            title="漏洞批量接入"
            description="导入 CSV / XLSX 后自动创建漏洞并启动闭环流程，重复编号将更新现有记录。"
            onImport={(file) => {
              const body = new FormData()
              body.append('file', file)
              fetch('/api/v1/vulnerabilities/import', { method: 'POST', headers: { Authorization: `Bearer ${localStorage.getItem('omega_token')}` }, body })
                .then(() => { show('漏洞导入任务已提交', 'success'); load() })
                .catch((error) => console.error('导入漏洞失败', error))
            }}
            onExport={(format) => { window.location.href = `/api/v1/vulnerabilities/export?fmt=${format}` }}
          />
        </div>
      </div>

      <DetailDrawer
        open={Boolean(selected)}
        title={selected?.title ?? ''}
        subtitle={selected ? `${selected.vuln_no} · ${selected.severity.toUpperCase()} · ${selected.status}` : ''}
        onClose={() => setSelected(null)}
      >
        {selected && (
          <>
            <div className="grid grid-cols-2 gap-3">
              {[
                ['CVE', selected.cve_id ?? '未关联'],
                ['CVSS', selected.cvss_score?.toFixed(1) ?? '未评分'],
                ['负责人', selected.assignee_id ? `#${selected.assignee_id}` : '未分配'],
                ['流程实例', `#${selected.workflow_instance_id ?? '—'}`],
              ].map(([label, value]) => (
                <div key={label} className="rounded-xl bg-slate-50 p-3">
                  <div className="text-[11px] text-slate-400">{label}</div>
                  <div className="mt-1 text-sm font-medium text-slate-800">{value}</div>
                </div>
              ))}
            </div>
            <div className="flex flex-wrap gap-2">
              {canNode('assign') && <Button size="sm" variant="outline" onClick={() => setAssignOpen(true)}><Send size={14} /> 派发</Button>}
              {canNode('confirm') && <Button size="sm" variant="outline" onClick={() => doTransition('confirm')}>确认</Button>}
              {canNode('fix') && <Button size="sm" onClick={() => doTransition('fix')}>标记修复</Button>}
              {canNode('retest') && <Button size="sm" variant="outline" onClick={() => doTransition('retest')}>复测</Button>}
              {canNode('close') && <Button size="sm" variant="secondary" onClick={() => doTransition('close')}>关闭</Button>}
            </div>
            <div>
              <div className="mb-3 text-sm font-semibold text-slate-800">流转时间线</div>
              <WorkflowTimeline items={history} />
            </div>
          </>
        )}
      </DetailDrawer>

      <Dialog open={assignOpen} onClose={() => setAssignOpen(false)} title="派发漏洞" description="指派后外包人员仅能查看该漏洞。">
        <div className="space-y-4">
          <label className="block text-xs text-slate-600">负责人账号 ID<Input value={assigneeId} onChange={(event) => setAssigneeId(event.target.value)} placeholder="例如 12" /></label>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setAssignOpen(false)}>取消</Button>
            <Button onClick={() => {
              if (!selected || !assigneeId) return
              assignVulnerability(selected.id, { assignee_id: Number(assigneeId) })
                .then(() => { show('漏洞已派发', 'success'); setAssignOpen(false); setSelected(null); load() })
                .catch((error) => console.error('派发失败', error))
            }}>确认派发</Button>
          </div>
        </div>
      </Dialog>

      <Dialog open={createOpen} onClose={() => setCreateOpen(false)} title="登记漏洞" description="登记后将自动启动 BPMN 闭环流程。">
        <div className="space-y-4">
          <label className="block text-xs text-slate-600">漏洞编号<Input value={createForm.vuln_no} onChange={(event) => setCreateForm({ ...createForm, vuln_no: event.target.value })} /></label>
          <label className="block text-xs text-slate-600">漏洞标题<Input value={createForm.title} onChange={(event) => setCreateForm({ ...createForm, title: event.target.value })} /></label>
          <Select value={createForm.severity} onChange={(event) => setCreateForm({ ...createForm, severity: event.target.value })}>
            <option value="critical">严重</option><option value="high">高危</option><option value="medium">中危</option><option value="low">低危</option>
          </Select>
          <label className="block text-xs text-slate-600">资产 ID（可选）<Input value={createForm.asset_id} onChange={(event) => setCreateForm({ ...createForm, asset_id: event.target.value })} /></label>
          <div className="flex justify-end gap-2">
            <Button variant="outline" onClick={() => setCreateOpen(false)}>取消</Button>
            <Button onClick={() => {
              createVulnerability({
                vuln_no: createForm.vuln_no,
                title: createForm.title,
                severity: createForm.severity,
                asset_id: createForm.asset_id ? Number(createForm.asset_id) : null,
              })
                .then(() => { show('漏洞已登记并启动流程', 'success'); setCreateOpen(false); load() })
                .catch((error) => console.error('登记漏洞失败', error))
            }}>登记并启动</Button>
          </div>
        </div>
      </Dialog>
    </div>
  )
}
