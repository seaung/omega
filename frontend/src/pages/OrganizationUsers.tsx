import { useEffect, useState } from 'react'
import { Building2, RefreshCw, ShieldCheck, UserPlus, UsersRound } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'
import { Dialog } from '@/components/ui/dialog'
import { DataTable, type Column } from '@/components/common/DataTable'
import { ImportExportPanel } from '@/components/common/ImportExportPanel'
import { listDepartments, listUsers, syncLdap, importUsers, createUser, type UserItem, type Department } from '@/api/users'
import { usePermissions } from '@/hooks/usePermissions'
import { useToast } from '@/stores/toast'

export function OrganizationUsers() {
  const [departments, setDepartments] = useState<Department[]>([])
  const [users, setUsers] = useState<UserItem[]>([])
  const [total, setTotal] = useState(0)
  const [page, setPage] = useState(1)
  const [keyword, setKeyword] = useState('')
  const [selectedDept, setSelectedDept] = useState('')
  const [dialogOpen, setDialogOpen] = useState(false)
  const [form, setForm] = useState({ username: '', nickname: '', password: '', role_codes: 'security_operator' })
  const { can } = usePermissions()
  const { show } = useToast()

  const loadUsers = () => {
    listUsers({ page, page_size: 10, keyword, department_id: selectedDept || undefined })
      .then((response) => {
        setUsers(response.items)
        setTotal(response.total)
      })
      .catch((error) => console.error('加载账号失败', error))
  }

  useEffect(() => {
    listDepartments().then(setDepartments).catch((error) => console.error('加载组织失败', error))
  }, [])
  useEffect(loadUsers, [page, selectedDept])

  const columns: Column<UserItem>[] = [
    { key: 'username', label: '账号', render: (row) => <span className="font-medium text-slate-800">{row.username}</span> },
    { key: 'nickname', label: '姓名' },
    { key: 'source', label: '来源', render: (row) => <Badge className="bg-slate-100 text-slate-600 ring-slate-200">{row.source}</Badge> },
    { key: 'status', label: '状态', render: (row) => <Badge className={row.status === 'active' ? 'bg-emerald-50 text-emerald-700' : 'bg-red-50 text-red-700'}>{row.status}</Badge> },
    { key: 'department_id', label: '组织', render: (row) => departments.find((item) => item.id === row.department_id)?.name ?? '未分配' },
  ]

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">组织账号与三员</h1>
          <p className="mt-1 text-sm text-slate-500">组织树、账号、三员互斥与 LDAP 同步状态集中管理。</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => { syncLdap().then((result) => show(`LDAP 同步完成：成功 ${result.success}，失败 ${result.failed}`, 'success')).catch((error) => console.error('LDAP 同步失败', error)) }}>
            <RefreshCw size={14} /> 同步 LDAP
          </Button>
          <Button disabled={!can('user:create')} onClick={() => setDialogOpen(true)}>
            <UserPlus size={14} /> 新建账号
          </Button>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[280px_1fr]">
        <Card>
          <CardHeader>
            <div>
              <CardTitle>组织架构</CardTitle>
              <p className="mt-1 text-xs text-slate-500">上下级路径由 path 字段维护</p>
            </div>
            <Building2 size={18} className="text-primary" />
          </CardHeader>
          <CardContent>
            <div className="space-y-1">
              <button
                onClick={() => { setSelectedDept(''); setPage(1) }}
                className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm transition ${!selectedDept ? 'bg-primary/10 text-primary' : 'text-slate-600 hover:bg-slate-50'}`}
              >
                <span>全部组织</span>
                <span className="text-xs">根节点</span>
              </button>
              {departments.map((item) => (
                <button
                  key={item.id}
                  onClick={() => { setSelectedDept(String(item.id)); setPage(1) }}
                  className={`flex w-full items-center justify-between rounded-lg px-3 py-2 text-left text-sm transition ${selectedDept === String(item.id) ? 'bg-primary/10 text-primary' : 'text-slate-600 hover:bg-slate-50'}`}
                  style={{ paddingLeft: `${12 + item.level * 16}px` }}
                >
                  <span>{item.name}</span>
                  <span className="text-xs text-slate-400">{item.code}</span>
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card>
            <CardHeader>
              <div>
                <CardTitle>账号列表</CardTitle>
                <p className="mt-1 text-xs text-slate-500">共 {total} 个账号，支持按组织与关键词筛选。</p>
              </div>
              <UsersRound size={18} className="text-primary" />
            </CardHeader>
            <CardContent>
              <div className="mb-4 flex flex-wrap gap-3">
                <Input value={keyword} onChange={(event) => setKeyword(event.target.value)} placeholder="搜索账号或姓名" className="max-w-xs" />
                <Button variant="outline" onClick={() => { setPage(1); loadUsers() }}>查询</Button>
                <Select value={selectedDept} onChange={(event) => { setSelectedDept(event.target.value); setPage(1) }} className="w-52">
                  <option value="">全部组织</option>
                  {departments.map((item) => <option key={item.id} value={item.id}>{item.name}</option>)}
                </Select>
              </div>
              <DataTable columns={columns} data={users} rowKey={(row) => row.id} page={page} pageSize={10} total={total} onPageChange={setPage} />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div>
                <CardTitle>三员与合规状态</CardTitle>
                <p className="mt-1 text-xs text-slate-500">系统管理员、安全保密管理员、安全审计员分权互斥。</p>
              </div>
              <ShieldCheck size={18} className="text-emerald-600" />
            </CardHeader>
            <CardContent>
              <div className="grid gap-3 md:grid-cols-3">
                {[
                  ['系统管理员', '账号与组织管理', 'sys_admin'],
                  ['安全保密管理员', '矩阵与漏洞权限', 'security_admin'],
                  ['安全审计员', '审计与报表只读', 'audit_admin'],
                ].map(([title, desc, code]) => (
                  <div key={code} className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
                    <div className="text-sm font-semibold text-slate-800">{title}</div>
                    <div className="mt-1 text-xs text-slate-500">{desc}</div>
                    <Badge className="mt-3 bg-emerald-50 text-emerald-700 ring-emerald-200">互斥约束已启用 · {code}</Badge>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <ImportExportPanel
            title="账号批量接入"
            description="支持 CSV / XLSX 文件批量创建账号，重复账号自动跳过，失败明细随批次记录。"
            onImport={(file) => importUsers(file).then(() => { show('账号导入任务已提交', 'success'); loadUsers() }).catch((error) => console.error('导入账号失败', error))}
            onExport={(format) => { window.location.href = `/api/v1/users/export?fmt=${format}` }}
          />
        </div>
      </div>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} title="新建账号" description="创建本地账号并分配业务角色。">
        <div className="space-y-4">
          <label className="block text-xs text-slate-600">账号<Input value={form.username} onChange={(event) => setForm({ ...form, username: event.target.value })} /></label>
          <label className="block text-xs text-slate-600">姓名<Input value={form.nickname} onChange={(event) => setForm({ ...form, nickname: event.target.value })} /></label>
          <label className="block text-xs text-slate-600">初始密码<Input type="password" value={form.password} onChange={(event) => setForm({ ...form, password: event.target.value })} /></label>
          <label className="block text-xs text-slate-600">角色编码（逗号分隔）<Input value={form.role_codes} onChange={(event) => setForm({ ...form, role_codes: event.target.value })} /></label>
          <div className="flex justify-end gap-2 pt-2">
            <Button variant="outline" onClick={() => setDialogOpen(false)}>取消</Button>
            <Button onClick={() => {
              createUser({ ...form, role_codes: form.role_codes.split(',').map((item) => item.trim()).filter(Boolean) })
                .then(() => { show('账号创建成功', 'success'); setDialogOpen(false); loadUsers() })
                .catch((error) => console.error('创建账号失败', error))
            }}>创建</Button>
          </div>
        </div>
      </Dialog>
    </div>
  )
}
