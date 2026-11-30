# 部署说明

## 环境要求

- Python 3.10+（推荐 3.12/3.14）
- PostgreSQL 14+ 与 Redis 6+
- Node.js 20+ 与 pnpm（前端）
- LDAP 服务（可选）

## 后端部署

1. 复制 `.env.example` 为 `.env`，填写数据库、Redis、JWT、LDAP 与 Celery 配置。
2. 安装依赖：`pip install -r requirements.txt`。
3. 执行迁移：`alembic upgrade head`。
4. 写入种子：`python cli.py seed`。
5. 创建三员账号：`python cli.py create-admin ...`。
6. 启动 API：`uvicorn main:create_app --factory --host 0.0.0.0 --port 9331`。
7. 启动 Worker：`celery -A app.tasks.celery_app.celery_app worker --loglevel=info`。
8. 启动 Beat：`celery -A app.tasks.celery_app.celery_app beat --loglevel=info`。

## Docker Compose

`docker compose up --build -d` 会启动 PostgreSQL、Redis、API、Worker 与 Beat。初始化命令需要在 API 容器内执行：

```bash
docker compose exec api alembic upgrade head
docker compose exec api python cli.py seed
docker compose exec api python cli.py create-admin --username security_admin --password '<password>' --roles security_admin
```

## 前端部署

开发模式：`cd frontend && pnpm dev`，Vite 代理 `/api` 到后端 9331。

生产构建：`cd frontend && pnpm build`，生成 `frontend/dist`。后端 `create_app` 会自动挂载该目录作为静态资源，访问 `http://host:9331` 即可。

## LDAP 配置

在 `.env` 中设置 `LDAP_ENABLED=true`，并填写 `LDAP_URL`、`LDAP_BIND_DN`、`LDAP_BIND_PASSWORD`、`LDAP_USER_BASE_DN`、`LDAP_GROUP_BASE_DN`。LDAP 组名（转小写）会与角色编码匹配，例如 `security_admin` 组映射安全保密管理员角色。

## 安全建议

- 生产环境必须修改 `JWT_SECRET_KEY` 与数据库密码。
- 将 `DB_ECHO` 保持为 `false`，避免日志记录敏感 SQL 参数。
- 通过网关限制 `/docs` 与 `/api/v1` 的访问来源。
- 审计日志目录 `var/logs` 应使用只读挂载或集中日志采集。
