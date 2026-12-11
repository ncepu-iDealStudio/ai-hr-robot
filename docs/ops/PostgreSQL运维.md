# PostgreSQL 运维

> 适用：从本机演示到生产部署。项目只支持 PostgreSQL，不支持 SQLite。  
> 迁移、备份、回滚和排障都在这一页；具体部署步骤见 [交给 IT 的部署说明](交给IT的部署说明.md)。

## 1. 两种拓扑

| 拓扑 | 数据库位置 | 适合 | 注意 |
|---|---|---|---|
| A. 同机容器 | `docker compose` 的 `postgres` 服务 | 单机、内网试用 | 数据在 Docker 卷 `pgdata` |
| B. 远程库 | 公司已有 PostgreSQL 16 | 有 DBA / 已有备份 | 必须用 override 覆盖 compose 的 `DATABASE_URL` |

## 2. 本机启动数据库

### 2.1 Docker（推荐）

```bash
cp .env.example .env
# 设置 POSTGRES_PASSWORD，首次初始化空卷时生效
docker compose up -d postgres
docker compose ps          # 等 STATUS 变成 healthy
```

默认：

- 用户：`hr`
- 库：`hr_ai_robot`
- 端口：`127.0.0.1:5432`
- 健康检查：`pg_isready -U hr -d hr_ai_robot`

### 2.2 本机已装 PostgreSQL

```bash
sudo -u postgres psql -c "CREATE ROLE hr LOGIN PASSWORD '换成强口令';"
sudo -u postgres psql -c "CREATE DATABASE hr_ai_robot OWNER hr;"
```

连接串：

```text
DATABASE_URL=postgresql+asyncpg://hr:换成强口令@127.0.0.1:5432/hr_ai_robot
```

> 密码里如果有 `@`、`:`、`/` 等字符，需要 URL 编码，否则连接串会被解析错。

## 3. 生产建库

```sql
CREATE ROLE hr_app LOGIN PASSWORD '<强随机口令>';
CREATE DATABASE hr_ai_robot OWNER hr_app;
GRANT ALL PRIVILEGES ON DATABASE hr_ai_robot TO hr_app;
```

生产建议：

- 应用账号与迁移账号分开；迁移账号只在升级时临时授权；
- 数据库只监听内网 / 回环，不直接暴露公网；
- 开启每日备份与至少 14 天保留；
- 磁盘、连接数、慢查询有监控。

## 4. 连接串与 compose

`.env`：

```dotenv
DATABASE_URL=postgresql+asyncpg://hr_app:<口令>@127.0.0.1:5432/hr_ai_robot
```

**注意：** `docker-compose.yml` 的 `app.environment.DATABASE_URL` 会覆盖 `env_file`。如果数据库不在 compose 网络里的 `postgres` 服务，必须用 `docker-compose.override.yml` 覆盖：

```yaml
services:
  app:
    environment:
      DATABASE_URL: postgresql+asyncpg://hr_app:<口令>@<远程库地址>:5432/hr_ai_robot
```

只改 `.env` 不会生效。

## 5. 迁移

```bash
.venv/bin/alembic upgrade head
.venv/bin/alembic current
.venv/bin/alembic check
```

- `alembic check` 输出 `No new upgrade operations detected.` 表示模型与迁移一致；
- 不要用 `create_all` 绕过迁移；
- 生产升级前先备份。

Docker 内：

```bash
docker compose exec app uv run --no-dev alembic current
docker compose exec app uv run --no-dev alembic upgrade head
docker compose exec app uv run --no-dev alembic check
```

## 6. 验证连接

```bash
curl -fsS http://127.0.0.1:8000/health | python3 -m json.tool
```

`components.database` 应为 `ok`。如果 503，看 `components.database_error`。

初始化演示数据（仅演示库）：

```bash
.venv/bin/python scripts/seed.py
```

不要对生产库执行 `scripts/seed.py --reset`；`--reset` 只允许 `*_test` / `*_e2e` 库。

## 7. 备份与恢复

```bash
# 备份
pg_dump "$DATABASE_URL" -Fc -f /backup/hr_$(date +%F).dump

# 恢复（先停应用）
pg_restore -d "$DATABASE_URL" --clean /backup/hr_2026-12-11.dump
```

完整流程见 [备份与恢复](备份与恢复.md)。

## 8. 常见错误

| 现象 | 原因 | 处理 |
|---|---|---|
| `InvalidCatalogName` / 库不存在 | 只建了角色没建库 | `CREATE DATABASE` |
| `password authentication failed` | 口令错误 / 特殊字符未编码 | 检查 `.env` 与 URL 编码 |
| `Connection refused` | PG 没启动 / 端口不对 | `pg_isready`、`ss -lntp` |
| `asyncpg` 超时 | 网络 / 防火墙 / 连接数满 | 检查安全组与 `max_connections` |
| `alembic check` 有差异 | 模型改了没生成迁移 | 生成迁移并提交 |
| 容器换了 `POSTGRES_PASSWORD` 不生效 | 口令只在空卷初始化时生效 | 进容器 `ALTER USER` |

## 9. 测试库

测试使用独立库，默认从 `DATABASE_URL` 派生 `<库名>_test`：

```bash
TEST_REQUIRE_LOCAL=1 pytest tests -q --timeout=90
```

- 不要把测试指向共享远程库；测试会 `TRUNCATE`；
- 需要固定测试库时设置 `TEST_DATABASE_URL`；
- 不希望自动拉起 Docker 时设置 `TEST_PG_AUTOSTART=0`。
