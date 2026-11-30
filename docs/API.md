# API 说明

## 统一约定

所有业务接口位于 `/api/v1` 下，响应结构为：

```json
{
  "code": 0,
  "message": "success",
  "data": {},
  "request_id": "..."
}
```

分页接口 `data` 包含 `items`、`total`、`page`、`page_size` 与 `pages`。错误响应 `code` 非 0，并携带 `error` 标识与 `request_id`。

认证使用 JWT：登录后将 `access_token` 放入 `Authorization: Bearer <token>`，或通过 `omega_session` Cookie 传递。前端可通过 `x-scene-code` 请求头切换管理矩阵场景。

## 接口分组

| 分组 | 前缀 | 说明 |
| --- | --- | --- |
| 认证 | `/auth` | 登录、当前用户、登出 |
| RBAC | `/rbac` | 角色、权限点、三员绑定查询 |
| 管理矩阵 | `/matrix` | 规则查询、保存、权限预览 |
| 账号组织 | `/users` | 组织树、账号 CRUD、角色分配、LDAP 同步、导入导出 |
| 资产 | `/assets` | 资产组、资产查询与创建 |
| 漏洞 | `/vulnerabilities` | 漏洞查询、创建、派发、流转、历史、导入导出 |
| 工作流 | `/workflow` | 待办、任务完成、流转历史 |
| 导入导出 | `/import-export` | 批次与失败明细 |
| 报表 | `/reports` | 看板、严重度、SLA、审计 |
| 系统 | `/health` | 健康检查 |

## 权限分层

- 功能权限：由角色权限点与管理矩阵共同决定，接口依赖校验。
- 数据权限：在 SQL 查询构造阶段下推，包含 `all`、`org_tree`、`org_self`、`asset_group`、`assigned_only`。
- 运营权限：流程节点操作前校验 `operation_nodes`，外包账号只能进入 `fix` 节点。

## 典型流程

1. `POST /auth/login` 获取令牌。
2. `GET /auth/me` 获取当前角色、权限与数据范围。
3. `POST /vulnerabilities` 登记漏洞并启动流程。
4. `POST /vulnerabilities/{id}/assign` 派发给负责人。
5. `POST /vulnerabilities/{id}/transition` 推进确认、修复、复测、关闭。
6. `GET /vulnerabilities/{id}/history` 查看完整流转记录。
7. `GET /reports/audits` 查看审计日志。
