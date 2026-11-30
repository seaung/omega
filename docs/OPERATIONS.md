# 运营手册

## 管理矩阵配置

管理矩阵由 `scene_code × role_code` 唯一定位一条规则，包含功能权限、数据范围、组织范围、资产组范围与运营节点。规则保存在 `management_matrix` 表，种子来自 `seed/matrix_seed.json`。

调整原则：

1. 先确定场景：漏洞闭环、资产运营、账号管理、审计报表。
2. 再确定角色：三员、管理/监管、安全运营、资产/应用/修复/外包角色。
3. 数据范围从宽到严为 `all`、`org_tree`、`org_self`、`asset_group`、`assigned_only`，多规则命中时取最严格范围。
4. 运营节点必须与 BPMN 节点编码一致，否则人员看不到待办。
5. 保存后调用缓存失效，Redis 不可用时自动回退数据库查询。

## 漏洞闭环流程

BPMN 文件：`workflow/bpmn/vulnerability_closure.bpmn`。节点顺序为发现、定级、派发、确认、修复、复测、关闭、归档。SpiffWorkflow 加载失败时退化为同顺序状态机，保证业务不中断。

每次节点推进会写入：

- `workflow_histories`：节点操作历史。
- `vulnerability_transitions`：漏洞状态变化。
- `audit_logs`：操作审计。
- `notifications`：超时提醒由 Celery Beat 定时生成。

## 三员合规

系统管理员负责账号与组织，安全保密管理员负责矩阵与漏洞权限，安全审计员只读审计与报表。任一账号同时只能绑定一种三员身份，重复分配会触发 `three_role_conflict`。

## 数据权限边界

- `all`：无过滤。
- `org_tree`：按 `sys_departments.path` 前缀匹配组织子树。
- `org_self`：仅本组织。
- `asset_group`：按资产组授权过滤。
- `assigned_only`：仅分配漏洞；接口返回时自动移除资产详情字段。

外包账号应为 `assigned_only`，且不要授予 `asset:view` 权限。

## 批量导入

- 账号导入字段：`username`、`nickname`、`password`、`email`、`mobile`、`department_id`、`role_codes`。
- 漏洞导入字段：`vuln_no`、`title`、`severity`、`description`、`cve_id`、`asset_id`。
- 每批记录写入 `import_batches`，失败行写入 `import_errors`，幂等键基于文件哈希。
- 导入默认更新同名账号/同编号漏洞，不会重复创建流程实例。

## 常见排查

- 登录失败：确认账号状态为 `active`，密码哈希有效，LDAP 绑定账号具备查询权限。
- 看不到待办：确认角色拥有对应 `operation_nodes`，且待办没有指定其他 `assignee_id`。
- 管理矩阵修改不生效：检查 `is_active`、有效时间、Redis 缓存是否已失效。
- 报表为空：确认当前账号的数据范围，报表与漏洞列表使用相同的权限过滤。
