# 交给 IT 的部署说明

> 一页完成生产部署交接；平台应用、权限和字段的截图步骤见对应链路教程。
> 以下示例使用 Linux + Docker Compose；真实口令只放服务器 `.env`，不要提交或发到群里。

## 1. 交付前准备

| 项目 | 要求 |
|---|---|
| 服务器 | Linux，Docker 24+ 与 Compose v2.20+，时区 `Asia/Shanghai` |
| 数据库 | PostgreSQL 16；默认同机容器，也可接公司远程库 |
| 网络 | 域名与 HTTPS；8000 仅监听回环，由 Nginx/Caddy 反向代理 |
| 邮箱 | 专用招聘邮箱及 SMTP/IMAP 授权码，或已验证域名的 Resend 账号 |
| 业务资料 | 公司、HR、主管、岗位；飞书/钉钉管理员按需配合 |
| 模型 | 可选；没有 Key 也能走确定性规则，不阻塞部署 |

先决定 `IM_CHANNEL=feishu / dingtalk / email` 之一；首次建议用 `email` + `MAIL_MODE=mock` 验收服务，再接真实通道。

## 2. 获取代码并配置密钥

```bash
git clone https://gitee.com/ncepu-bj/hr-ai-robot.git /opt/hr-ai-robot && cd /opt/hr-ai-robot
cp .env.example .env && chmod 600 .env
python3 -c "import secrets; print(secrets.token_urlsafe(24))"  # 分别生成两个独立随机串
```

至少修改 `.env` 中这些值；其余保持默认，之后在配置台补齐：

```dotenv
POSTGRES_PASSWORD=<数据库强口令>
API_TOKEN=<接口随机令牌>
ADMIN_PASSWORD=<配置台随机口令>
PUBLIC_BASE_URL=https://hr.example.com
IM_CHANNEL=email
MAIL_MODE=mock
```

## 3. 启动同机 PostgreSQL 与应用

```bash
docker compose up -d postgres && docker compose ps  # postgres 应为 healthy
docker compose up -d --build app && docker compose logs --tail=100 app
docker compose exec app uv run --no-dev alembic current
docker compose exec app uv run --no-dev alembic check
```

`AUTO_MIGRATE=true` 时启动会自动执行 `alembic upgrade head`；不要用 `create_all` 代替迁移。
Compose 会用 `postgresql+asyncpg://hr:<POSTGRES_PASSWORD>@postgres:5432/hr_ai_robot` 覆盖 `.env` 的 `DATABASE_URL`。
`POSTGRES_PASSWORD` 只在首次初始化空卷时生效；已有卷改密码须执行 `ALTER USER`，再同步 `.env`。

### 使用公司远程 PostgreSQL 时

先建专用账号和 `hr_ai_robot` 库，账号需能建表、建索引和改表；协议用 `postgresql+asyncpg://`，特殊字符要 URL 编码。新建不入库的 `docker-compose.override.yml` 覆盖主文件连接串：

```yaml
services:
  app:
    environment:
      DATABASE_URL: postgresql+asyncpg://hr_app:<URL编码后的口令>@pg.example.internal:5432/hr_ai_robot
```

随后执行 `docker compose up -d --build --no-deps app`，只启动应用；远程库须允许应用服务器 IP 访问，数据库端口不要暴露到公网。

## 4. 配置 HTTPS 与业务通道

Nginx 最小配置如下；证书路径按实际域名替换：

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

- 若用 Resend 入站，配置 `RESEND_API_KEY`、`RESEND_WEBHOOK_SECRET`、`RESEND_FROM`，订阅 `email.received` 到 `https://hr.example.com/api/v1/webhooks/resend`，并设 `INBOUND_POLL_SECONDS=0`。
- 若用公司邮箱，正式启用时设 `MAIL_MODE=live`，配置 SMTP/IMAP、授权码与 `MAIL_ALLOWED_DOMAINS`；建议先归档旧邮件，避免首次收信处理历史邮件。
- 飞书按[飞书链路教程](../guide/飞书链路_完整配置.md)建应用、开权限、发布并常驻长连接；钉钉按[钉钉链路教程](../guide/钉钉链路_完整配置.md)使用企业内部应用与 Stream。
- 模型可在 `/admin/models` 配置供应商链；手工配置单模型时，Key 统一写 `OPENAI_API_KEY`，且 `OPENAI_BASE_URL` 必须与模型供应商一致。

## 5. 初始化与验收

1. 打开 `https://hr.example.com/admin`，按[IT 视角清单](../guide/IT管理员配置手册.md)依次配置公司、邮箱、渠道、部门、岗位、模型。
2. 清空岗位规则里的 `always_pass_names`；正式收发改为 `live`，切换 `IM_CHANNEL` 后重启应用。
3. 执行健康检查：`curl -fsS https://hr.example.com/livez`、`curl -fsS https://hr.example.com/health`；后者应显示数据库正常。
4. 在系统体检页消除阻断项，再按所选链路教程跑通：收简历 → 主管反馈 → HR 确认 → 候选人回执。
5. 配置台按单进程设计，不要直接增加 Uvicorn workers；应用与定时任务由 Docker 常驻，不依赖交互终端。

## 6. 备份、升级与交接

同机数据库执行以下备份；远程库交由 DBA 备份，远程拓扑升级时继续带 `--no-deps`。

```bash
mkdir -p /backup
docker compose exec -T postgres pg_dump -U hr -d hr_ai_robot -Fc > /backup/hr_$(date +%F).dump
tar -czf /backup/var_$(date +%F).tar.gz -C /opt/hr-ai-robot var
# 升级：先备份，再 git pull && docker compose up -d --build app，最后检查日志与 /health
```

数据库与 `var/`（简历原件、压缩包、配置备份）都要备份，至少每日一次并实际演练恢复；详见[备份与恢复](备份与恢复.md)。
回滚先切回上一 tag/commit 并重建；已执行迁移时先确认 `downgrade` 真实可逆，不可逆则恢复升级前备份，不要只改版本号。
交接时提供配置台网址、管理员口令的安全交付方式、所选链路、数据库拓扑、备份位置和负责人；不要把 Secret 写进交接文档。
异常按[故障排查](故障排查.md)定位；建库、连接串与数据库日常维护见[PostgreSQL 运维](PostgreSQL运维.md)。
