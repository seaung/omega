import { useEffect, useMemo, useState } from 'react'
import { Grid2X2, Plus, RefreshCw } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Input } from '@/components/ui/input'
import { Select } from '@/components/ui/select'
import { Dialog } from '@/components/ui/dialog'
import { DataTable, type Column } from '@/components/common/DataTable'
import { listMatrix, previewMatrix, saveMatrixRule, type MatrixRule } from '@/api/rbac'
import { usePermissions } from '@/hooks/usePermissions'
import { useToast } from '@/stores/toast'

const scenes = [
  { value: 'vulnerability_closure', label: '漏洞闭环' },
  { value: 'asset_operations', label: '资产运营' },
  { value: 'user_management', label: '账号管理' },
  { value: 'audit_report', label: '审计报表' },
]

const scopeLabel: Record<string, string> = {
  all: '全局',
  org_tree: '组织树',
  org_self: '本组织',
  asset_group: '资产组',
  assigned_only: '仅分配',
}

export function MatrixAdmin() {
  const [scene, setScene] = useState('vulnerability_closure')
  const [rules, setRules] = useState<MatrixRule[]>([])
  const [preview, setPreview] = useState<Array<{ role_code: string; data_scope: string; function_codes: string[]; operation_nodes: string[] }>>([])
  const [editing, setEditing] = useState<MatrixRule | null>(null)
  const [dialogOpen, setDialogOpen] = useState(false)
  const { can } = usePermissions()
  const { show } = useToast()

  const load = () => {
    listMatrix(scene).then(setRules).catch((error) => console.error('加载矩阵失败', error))
    previewMatrix(scene).then(setPreview).catch((error) => console.error('加载矩阵预览失败', error))
  }

  useEffect(load, [scene])

  const columns = useMemo<Column<MatrixRule>[]>(
    () => [
      { key: 'role_code', label: '角色', render: (row) => <span className="font-medium text-slate-800">{row.role_code}</span> },
      { key: 'function_codes', label: '功能权限', render: (row) => <div className="flex flex-wrap gap-1">{row.function_codes.slice(0, 3).map((code) => <Badge key={code} className="bg-slate-100 text-slate-600 ring-slate-200">{code}</Badge>)}{row.function_codes.length > 3 && <span className="text-xs text-slate-400">+{row.function_codes.length - 3}</span>}</div> },
      { key: 'data_scope', label: '数据范围', render: (row) => <Badge className="bg-blue-50 text-primary ring-blue-200">{scopeLabel[row.data_scope] ?? row.data_scope}</Badge> },
      { key: 'operation_nodes', label: '运营节点', render: (row) => <span className="text-xs text-slate-600">{row.operation_nodes.join(' → ') || '只读'}</span> },
      { key: 'priority', label: '优先级' },
      {
        key: 'actions',
        label: '操作',
        render: (row) => (
          <Button size="sm" variant="outline" disabled={!can('matrix:manage')} onClick={() => { setEditing(row); setDialogOpen(true) }}>
            编辑
          </Button>
        ),
      },
    ],
    [can],
  )

  const save = () => {
    if (!editing) return
    saveMatrixRule(editing)
      .then(() => {
        show('管理矩阵已保存并刷新缓存', 'success')
        setDialogOpen(false)
        load()
      })
      .catch((error) => console.error('保存矩阵失败', error))
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-semibold tracking-tight text-slate-900">管理矩阵与权限</h1>
          <p className="mt-1 text-sm text-slate-500">场景 × 角色 × 功能 × 数据范围 × 运营环节，集中配置并即时生效。</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={load}><RefreshCw size={14} /> 刷新</Button>
          <Button disabled={!can('matrix:manage')} onClick={() => { setEditing(null); setDialogOpen(true) }}>
            <Plus size={14} /> 新增规则
          </Button>
        </div>
      </div>

      <Card>
        <CardHeader>
          <div>
            <CardTitle>场景规则</CardTitle>
            <p className="mt-1 text-xs text-slate-500">选择业务场景查看当前生效的授权规则。</p>
          </div>
          <Select value={scene} onChange={(event) => setScene(event.target.value)} className="w-52">
            {scenes.map((item) => <option key={item.value} value={item.value}>{item.label}</option>)}
          </Select>
        </CardHeader>
        <CardContent>
          <DataTable columns={columns} data={rules} rowKey={(row) => row.id} />
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <div>
            <CardTitle>当前账号权限预览</CardTitle>
            <p className="mt-1 text-xs text-slate-500">由后端解析管理矩阵后返回，前端仅作展示。</p>
          </div>
          <Grid2X2 size={18} className="text-primary" />
        </CardHeader>
        <CardContent>
          <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
            {preview.map((item) => (
              <div key={item.role_code} className="rounded-xl border border-slate-200 bg-slate-50/70 p-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm font-semibold text-slate-800">{item.role_code}</span>
                  <Badge className="bg-primary/10 text-primary ring-primary/20">{scopeLabel[item.data_scope] ?? item.data_scope}</Badge>
                </div>
                <div className="mt-3 text-xs text-slate-500">功能 {item.function_codes.length} 项 · 节点 {item.operation_nodes.length} 个</div>
                <div className="mt-2 flex flex-wrap gap-1">
                  {item.operation_nodes.map((node) => <Badge key={node} className="bg-white text-slate-600 ring-slate-200">{node}</Badge>)}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} title={editing ? '编辑矩阵规则' : '新增矩阵规则'} description="修改会立即影响后端权限判定，请谨慎操作。">
        {editing && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <label className="text-xs text-slate-600">场景编码<Input value={editing.scene_code} onChange={(event) => setEditing({ ...editing, scene_code: event.target.value })} /></label>
              <label className="text-xs text-slate-600">角色编码<Input value={editing.role_code} onChange={(event) => setEditing({ ...editing, role_code: event.target.value })} /></label>
            </div>
            <label className="block text-xs text-slate-600">功能权限（逗号分隔）<Input value={editing.function_codes.join(',')} onChange={(event) => setEditing({ ...editing, function_codes: event.target.value.split(',').map((item) => item.trim()).filter(Boolean) })} /></label>
            <label className="block text-xs text-slate-600">运营节点（逗号分隔）<Input value={editing.operation_nodes.join(',')} onChange={(event) => setEditing({ ...editing, operation_nodes: event.target.value.split(',').map((item) => item.trim()).filter(Boolean) })} /></label>
            <div className="flex justify-end gap-2 pt-2">
              <Button variant="outline" onClick={() => setDialogOpen(false)}>取消</Button>
              <Button onClick={save}>保存并发布</Button>
            </div>
          </div>
        )}
        {!editing && <div className="rounded-xl bg-slate-50 p-4 text-sm text-slate-500">请选择已有规则进行编辑，新增规则请使用种子配置或 API 提交完整字段。</div>}
      </Dialog>
    </div>
  )
}
