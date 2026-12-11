# 部署手册（Linux / Docker / PostgreSQL）

> 适用版本：2026-12-11<br>
> 目标：从一台空服务器部署到 `/livez`、`/health`、`/docs`、`/admin` 可用。  
> 本文所有口令、域名、邮箱均用占位符；不要把真实凭据写进仓库或聊天。

## 0. 两种部署路径

### A. 本机开发 / 演示（最快）

前置：Python 3.11–3.13、Docker（或本机 PostgreSQL 16）。

```bash
git clone https://github.com/ncepu-iDealStudio/ai-hr-robot.git
cd ai-hr-robot
cp .env.example .env
# 至少设置 ADMIN_PASSWORD、API_TOKEN；演示保持 MAIL_MODE=mock、IM_CHANNEL=email
# 用 Docker 起 PG 时：POSTGRES_PASSWORD 必须与 DATABASE_URL 里的口令一致
# 本机演示可设 POSTGRES_PASSWORD=hr；正式环境用强口令并同时改 DATABASE_URL
docker compose up -d postgres
python3 -m venv .venv && . .venv/bin/activate
pip install -e .
alembic upgrade head
uvicorn core.main:app --reload
```

验证：

```bash
curl -fsS http://127.0.0.1:8000/livez
curl -fsS http://127.0.0.1:8000/health | python3 -m json.tool
```

打开 `http://127.0.0.1:8000/admin`，用 `ADMIN_PASSWORD` 登录。

### B. 正式 Linux 部署

按本文第 2–13 节执行：专用用户、生产数据库、`.env`、systemd 或 Docker、TLS、Resend Webhook、备份与回滚。

## 1. 依赖

| 组件 | 要求 |
|---|---|
| Python | 3.11 – 3.13（本机验证 3.12） |
| PostgreSQL | 16（生产/测试同方言） |
| Docker | 可选；`docker compose` v2 |
| 系统库 | `libmagic1`、`poppler-utils`（PDF/DOCX 解析） |
| 反向代理 | Nginx/Caddy（TLS 与域名） |

## 1.1 运行约束（先看，能省掉一类怪问题）

- **配置台按单进程运行设计**：两步保存的「待确认令牌」、登录失败计数存在进程内存。
  用 `uvicorn --workers N`（N>1）时，预演请求与确认请求可能落到不同进程，
  表现为「确认时提示令牌不存在」；也见第 12 节。建议配置台只跑一个进程，
  需要扩容时把配置台与业务接口分开部署，或使用带粘性会话的网关。
- 定时任务（每日筛选、收信轮询、Resend 重试）都带 PG 咨询锁，可多副本；
  但配置台本身仍建议单实例。
- Resend 入站只依赖 webhook，不需要 IMAP 轮询：把 `INBOUND_POLL_SECONDS` 设为 `0`
  可以少一轮无意义的收信操作。验签依赖 Python 包 `svix`（已列入 `pyproject.toml`，
  `pip install -e .` 会自动安装）。

## 2. 目录与用户

```bash
sudo useradd -r -s /bin/false hrbot || true
sudo mkdir -p /opt/hr-ai-robot /var/lib/hr-ai-robot
sudo chown -R hrbot:hrbot /opt/hr-ai-robot /var/lib/hr-ai-robot
```

代码放在 `/opt/hr-ai-robot`，运行数据（`var/`）可软链或配置到 `/var/lib/hr-ai-robot`。

## 3. 数据库

```sql
CREATE ROLE hr_app LOGIN PASSWORD '<强随机口令>';
CREATE DATABASE hr_ai_robot OWNER hr_app;
-- 只给业务库权限，不给 DDL；迁移用单独账号或临时授权
GRANT ALL PRIVILEGES ON DATABASE hr_ai_robot TO hr_app;
```

连接串：

```text
DATABASE_URL=postgresql+asyncpg://hr_app:<强随机口令>@127.0.0.1:5432/hr_ai_robot
```

## 4. 拉取代码与安装依赖

```bash
# 工作室 Gitee（国内推荐）
git clone https://gitee.com/ncepu-bj/hr-ai-robot.git /opt/hr-ai-robot

# 或 GitHub
# git clone https://github.com/ncepu-iDealStudio/ai-hr-robot.git /opt/hr-ai-robot

cd /opt/hr-ai-robot
python3 -m venv .venv
. .venv/bin/activate
pip install -i https://pypi.tuna.tsinghua.edu.cn/simple -e .
# 如果不想 editable，可直接 pip install 运行依赖；见 pyproject.toml
```

## 5. 配置 `.env`

```bash
cp .env.example .env
chmod 600 .env
```

必须设置：

```dotenv
ENVIRONMENT=prod
API_TOKEN=<至少 24 位随机串>
ADMIN_PASSWORD=<至少 24 位随机串>
DATABASE_URL=postgresql+asyncpg://hr_app:<口令>@127.0.0.1:5432/hr_ai_robot
PUBLIC_BASE_URL=https://hr.example.com

# 三选一
IM_CHANNEL=feishu        # 或 dingtalk / email

# 邮件
MAIL_MODE=live
MAIL_PROVIDER=smtp       # 或 resend
MAIL_INBOUND_PROVIDER=imap  # 或 resend（用 resend 时把 INBOUND_POLL_SECONDS 设为 0）
INBOUND_POLL_SECONDS=300
HR_MAILBOX=hr@example.com
MAIL_ALLOWED_DOMAINS=example.com

# Resend（仅使用 Resend 时）
RESEND_API_KEY=
RESEND_WEBHOOK_SECRET=
RESEND_FROM=hr@example.com
```

生成随机串：

```bash
python -c "import secrets; print(secrets.token_urlsafe(24))"
```

## 6. 迁移与启动

```bash
.venv/bin/alembic upgrade head
.venv/bin/alembic check
.venv/bin/uvicorn core.main:app --host 0.0.0.0 --port 8000
```

生产建议用 systemd：

```ini
[Unit]
Description=AI-HR Robot
After=network.target postgresql.service

[Service]
User=hrbot
WorkingDirectory=/opt/hr-ai-robot
EnvironmentFile=/opt/hr-ai-robot/.env
ExecStart=/opt/hr-ai-robot/.venv/bin/uvicorn core.main:app --host 127.0.0.1 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

## 7. Docker

```bash
cp .env.example .env
# 填 POSTGRES_PASSWORD 与业务配置
docker compose up -d --build
docker compose logs -f app
```

注意：`docker-compose.yml` 的 `DATABASE_URL` 是硬编码容器内地址，远程库拓扑需用 override 覆盖，详见 [PostgreSQL 运维](PostgreSQL运维.md)。

## 8. 反向代理 / TLS

Nginx 最小配置：

```nginx
server {
  listen 443 ssl;
  server_name hr.example.com;
  ssl_certificate     /etc/letsencrypt/live/hr.example.com/fullchain.pem;
  ssl_certificate_key /etc/letsencrypt/live/hr.example.com/privkey.pem;

  location / {
    proxy_pass http://127.0.0.1:8000;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
  }
}
```

Resend webhook 需要公网 HTTPS 地址：`https://hr.example.com/api/v1/webhooks/resend`。

## 9. 验证

```bash
curl -fsS https://hr.example.com/livez
curl -fsS https://hr.example.com/health | python -m json.tool
curl -fsS -H "X-API-Token: $API_TOKEN" https://hr.example.com/api/v1/ops/metrics | head
```

打开 `https://hr.example.com/admin`，用 `ADMIN_PASSWORD` 登录，按「安装向导」逐项补齐。

## 10. 备份与恢复

- 配置：每次保存前自动备份到 `var/backup/env/`；部门/岗位/公司覆盖层也在同目录。
- 数据库：用 `pg_dump` 每日备份，保留至少 14 天；恢复前先停应用。
- 简历原件：`var/resumes/`、`var/packages/`；按公司隐私政策保留/清理。

```bash
pg_dump "$DATABASE_URL" -Fc -f /backup/hr_$(date +%F).dump
pg_restore -d "$DATABASE_URL" --clean /backup/hr_2026-12-10.dump
```

完整恢复顺序、演练清单与权限要求见 [备份与恢复](备份与恢复.md)。

## 11. 升级与回滚

1. 备份数据库和 `.env`；
2. 拉取新代码，`pip install -e .`；
3. `alembic upgrade head`；
4. 重启服务；
5. 回滚：切回上一提交，`alembic downgrade <上一版本>`（仅当迁移可逆），恢复数据库备份。

## 12. 常见问题

| 现象 | 排查 |
|---|---|
| `/health` 503 | 数据库连不上；看 `components.database_error` |
| `/admin` 打不开 | 未设 `ADMIN_PASSWORD`/`API_TOKEN`；这是刻意拒绝裸奔 |
| 保存后不生效 | 渠道/长连接类配置需要重启；模型/系统参数会自动热重载 |
| 确认保存提示「令牌不存在/已过期」 | 多 worker 下预演与确认落到不同进程，或超过 5 分钟有效期；按 1.1 节改为单进程后重试 |
| 飞书文件发不出 | 应用缺 `im:resource:upload` |
| 钉钉不响应 | 群里必须 @ 机器人；Stream 是否在线看日志 `dingtalk.stream.*` |
| Resend webhook 401 | 签名密钥不对或使用了重新序列化的 body |
| 测试卡住 | 确认本机 PG、`TEST_REQUIRE_LOCAL=1`、`--timeout=90` |

更多故障分支见 [故障排查](故障排查.md)。

## 13. 上线检查清单

- [ ] `ENVIRONMENT=prod`
- [ ] `API_TOKEN`、`ADMIN_PASSWORD` 已设强随机值
- [ ] `config/positions.yaml` 的 `always_pass_names` 已清空
- [ ] 数据库使用专用账号，口令只在 `.env`
- [ ] 飞书 `im:resource:upload` 已授权并发布
- [ ] 各部门主管邮箱与平台 ID 已配置
- [ ] 纯邮件模式已设置 `MAIL_ALLOWED_DOMAINS`
- [ ] `/docs` 生产环境按需关闭或加鉴权
- [ ] 日志 `var/logs/app.log` 有写入且轮转
- [ ] 服务由 systemd/Docker 守护，不依赖交互终端
- [ ] 全量测试在本机隔离 PG 通过
- [ ] 备份与恢复演练完成
- [ ] 打 tag（如 `v1.0.0`）
