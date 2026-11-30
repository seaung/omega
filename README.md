# Omega 漏洞管理运营平台

Omega 是一套面向网络安全运营、SDLC、DevSecOps 与合规考核的漏洞管理闭环平台。平台以组织层级和管理矩阵为核心，将管理人员、监管人员、安全管理员、资产负责人、应用开发负责人、漏洞修复负责人和外包人员纳入统一权限框架，实现漏洞从发现、定级、派发、确认、修复、复测、关闭到归档的可追溯闭环。

## 核心能力

- 管理层级：组织树路径、上下级管理、同层级自我管理。
- 多员协同：按角色参与不同流程节点，全局或局部视图只读。
- 分权分责：功能权限、数据权限、运营权限三层控制；外包账号仅可见分配漏洞。
- 三员合规：系统管理员、安全保密管理员、安全审计员分权互斥，审计日志只增不改。
- 流程闭环：SpiffWorkflow + BPMN 驱动漏洞状态流转，权限由管理矩阵控制。
- 批量接入：LDAP 同步、CSV/XLSX 账号与漏洞导入导出。
- 异步运营：Celery 处理同步、通知、超时升级与报表预计算。
- 可视化：React 管理端提供工作台、矩阵、组织账号、资产漏洞与流程报表页面。

## 目录结构

- `app/`：FastAPI 应用、模型、schema、服务、API、任务。
- `seed/`：RBAC 与管理矩阵种子数据。
- `workflow/bpmn/`：漏洞闭环流程定义。
- `migrations/`：Alembic 迁移。
- `frontend/`：React + TypeScript + Vite 管理端。
- `docs/`：API、部署与运维文档。

## 本地启动

### 后端

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python cli.py init-db
python cli.py seed
python cli.py create-admin --username security_admin --password 'ChangeMe123!' --nickname 安全管理员 --roles security_admin
python main.py
```

默认地址：`http://127.0.0.1:9331`，接口文档：`http://127.0.0.1:9331/docs`。

开发环境可使用 SQLite：`DB_TYPE=sqlite`。生产环境请使用 PostgreSQL，并执行 `alembic upgrade head`。

### 前端

```bash
cd frontend
pnpm install
pnpm dev
```

开发地址：`http://127.0.0.1:5173`，已配置 `/api` 代理到 9331 端口。

### Docker Compose

```bash
docker compose up --build -d
docker compose exec api python cli.py seed
docker compose exec api python cli.py create-admin --username security_admin --password 'ChangeMe123!' --roles security_admin
```

## 默认账号

种子数据不会自动创建账号。请使用 `cli.py create-admin` 分别创建三员账号，避免三员互斥被绕过：

```bash
python cli.py create-admin --username sys_admin --password '<password>' --roles sys_admin
python cli.py create-admin --username security_admin --password '<password>' --roles security_admin
python cli.py create-admin --username audit_admin --password '<password>' --roles audit_admin
```

## 验证

```bash
pytest -q
cd frontend && pnpm e2e
```

详细说明见 `docs/DEPLOYMENT.md` 与 `docs/OPERATIONS.md`。
