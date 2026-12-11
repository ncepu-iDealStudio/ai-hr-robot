# AI-HR 简历筛选与面试邀约自动化系统

> 面向企业：简历进入 → 解析与筛选 → 按部门分发 → 主管反馈 → HR 确认 → 面试邀约与回执。
> 产品只聚焦**简历筛选自动化**和**面试邀约自动化**两条核心闭环。
> Web 配置台用于部署阶段的企业级初始化与个性化配置，不是完整 ATS，也不是候选人管理平台。

**在线文档：** <https://ncepu-idealstudio.github.io/ai-hr-robot/>

---

## 0. 我该先看哪份文档

| 你是谁 | 从这里开始 |
|---|---|
| **公司负责人 / 第一次接触** | [产品介绍](docs/product/产品介绍.md) → [使用场景](docs/product/使用场景.md) → [边界与安全](docs/product/产品边界与安全.md) |
| **HR** | [快速开始（非技术版）](docs/guide/快速开始_非技术版.md) → [HR 日常使用手册](docs/guide/HR日常使用手册.md) |
| **部门主管** | [部门主管使用手册](docs/guide/部门主管使用手册.md) |
| **公司 IT / 要装系统** | [交给 IT 的部署说明](docs/ops/交给IT的部署说明.md) → [IT 管理员配置手册](docs/guide/IT管理员配置手册.md) |
| **没有飞书 / 钉钉** | [纯邮件模式教程](docs/guide/纯邮件模式教程.md) |
| **开发 / 运维 / 评审** | 本文 → [API 文档](docs/API.md) → [故障排查](docs/ops/故障排查.md) |
| **遇到问题** | [常见问题](docs/guide/常见问题.md) |

## 1. 这是个什么产品

AI-HR 是一个面向企业的 **AI 简历筛选与面试邀约自动化系统**，聚焦两条核心业务闭环：

### 1.1 简历筛选自动化

接收候选人简历 → 解析内容 → 按企业配置的岗位要求筛选 → 输出筛选结果 → 按流程通知相关人员。

### 1.2 面试邀约自动化

根据筛选结果进入邀约流程 → 按企业配置联系主管 / HR → 通过企业启用的办公渠道发送邀约 → 处理确认、改期、放弃等反馈和业务状态。

```text
简历筛选：收简历 → 解析 → 筛选 → 结果通知
面试邀约：主管反馈 → HR 审批 → 发送邀约 → 候选人回执
```

**Web 配置台不是招聘管理后台。** 它用于部署阶段完成企业基本信息、组织架构、岗位规则、主管、LLM、飞书/钉钉、邮件、流程参数和安全设置。

**安全闸门：** 主管提出面试安排只生成草稿；只有 HR 明确回复「确认」后，系统才会给候选人发正式面试通知。

### 1.3 产品能力分级（摘要）

| 能力 | 产品定位 |
|---|---|
| 简历接收与解析 | 核心业务 |
| AI 简历筛选 | 核心业务 |
| 面试邀约 | 核心业务 |
| 邀约反馈处理 | 核心业务 |
| 企业组织 / 岗位 / 主管配置 | 部署配置 |
| LLM / 办公软件 / 邮件管理 | 部署配置 |
| 系统健康检查、审计、备份 | 运维能力 |
| 独立候选人列表 UI、候选人看板、完整 ATS | **非目标** |

完整的能力矩阵（含实现状态与证据）见 [产品边界与安全](docs/product/产品边界与安全.md)。

## 2. 三种运行模式

| 模式 | 适用 | 说明 |
|---|---|---|
| 飞书 | 公司日常用飞书 | 群机器人 + 应用身份；压缩包需要文件上传权限 |
| 钉钉 | 公司日常用钉钉 | Stream 长连接；群里必须 @ 机器人 |
| 纯邮件 | 没有飞书 / 钉钉 | 不需要 IM 凭证；主管、HR、候选人全部用邮箱 |

三种模式共用同一套筛选、审批和候选人邮件闭环。纯邮件模式仍然需要配置 SMTP / IMAP 或 Resend。

## 3. 本机 5 分钟跑起来

前置：Python 3.11–3.13、Docker（或本机 PostgreSQL 16）。

```bash
git clone https://github.com/ncepu-iDealStudio/ai-hr-robot.git
cd ai-hr-robot
cp .env.example .env
```

编辑 `.env`，至少设置：

```dotenv
ENVIRONMENT=dev
ADMIN_PASSWORD=<强随机>
API_TOKEN=<强随机>
DATABASE_URL=postgresql+asyncpg://hr:hr@127.0.0.1:5432/hr_ai_robot
POSTGRES_PASSWORD=hr    # 仅本机演示；必须与 DATABASE_URL 里的口令一致
IM_CHANNEL=email
MAIL_MODE=mock
LLM_MODE=off
```

> `.env.example` 默认 `POSTGRES_PASSWORD=please-change-me`，与示例 `DATABASE_URL` 的 `hr:hr` 不一致。
> 用 Docker 起 PG 时，要么把 `POSTGRES_PASSWORD` 改成 `hr`（仅本机演示），要么把 `DATABASE_URL`
> 改成与 `POSTGRES_PASSWORD` 相同的口令；正式环境必须用强口令并同时修改两处。

启动数据库与依赖：

```bash
docker compose up -d postgres
python3 -m venv .venv && . .venv/bin/activate
pip install -e .
alembic upgrade head
uvicorn core.main:app --reload
```

打开：

- 配置台：<http://127.0.0.1:8000/admin>
- 安装向导：<http://127.0.0.1:8000/admin/setup>
- 健康检查：<http://127.0.0.1:8000/health>
- 接口文档：<http://127.0.0.1:8000/docs>

验证：

```bash
curl -fsS http://127.0.0.1:8000/livez
curl -fsS http://127.0.0.1:8000/health | python3 -m json.tool
```

可选：写入演示部门与候选人：

```bash
python scripts/seed.py
python scripts/ingest_sample.py --direct
```

> 没有 Docker 时，用本机 PostgreSQL 16 建库即可，见 [PostgreSQL 运维](docs/ops/PostgreSQL运维.md)。

## 4. 正式部署

完整步骤见 [交给 IT 的部署说明](docs/ops/交给IT的部署说明.md)，最小路径：

```bash
git clone https://gitee.com/ncepu-bj/hr-ai-robot.git /opt/hr-ai-robot
cd /opt/hr-ai-robot
python3 -m venv .venv && . .venv/bin/activate
pip install -e .
cp .env.example .env && chmod 600 .env
# 设置 ENVIRONMENT=prod、DATABASE_URL、ADMIN_PASSWORD、API_TOKEN、邮箱与渠道
alembic upgrade head
alembic check
uvicorn core.main:app --host 0.0.0.0 --port 8000
```

生产建议 systemd 或 Docker 守护、Nginx / Caddy TLS、独立数据库账号、每日备份。Resend 入站需要公网 HTTPS Webhook：`/api/v1/webhooks/resend`。

## 5. 配置台能做什么

`/admin` 是给 IT 管理员用的，不需要手改 YAML：

- **公司与邮箱**：公司名、HR 资料、招聘收件邮箱、面试地点、调度；
- **组织与主管**：新增部门、主管姓名/称呼/邮箱、飞书 open_id、钉钉 userId、两套部门群；
- **岗位与筛选**：关键词、硬性条件、权重、阈值、启停；
- **办公软件**：飞书 / 钉钉 / 纯邮件模式与运行字段；
- **邮箱**：SMTP / IMAP / Resend、允许域名、HR 告警邮箱；
- **大模型**：多供应商、Base URL、模型、Key、优先级、启停、连通性探测；
- **系统体检 / 安装向导**：缺什么、去哪修；
- **审计**：谁在什么时候改了什么，不记录密钥值。

模型 / 系统 / 连接页支持「预演 → 确认」两步保存；公司 / 组织 / 岗位页是「校验 + 备份 + 原子写 + 审计」。

## 6. 文档站

在线地址：<https://ncepu-idealstudio.github.io/ai-hr-robot/>。

由工作室仓库 `ncepu-iDealStudio/ai-hr-robot` 的 `docs-pages` 工作流构建并发布，
发布源为 GitHub Actions。源文件是 `docs/` 下的 Markdown，
`scripts/build_docs_site.py` 只挑选对外页面、复制截图与流程图，并改写站内链接；
交付报告、质量审计、设计稿不进入站点。

```bash
pip install "mkdocs-material>=9.5"
python scripts/build_docs_site.py
cd site_src && mkdocs serve   # 本地预览
```

## 7. 技术栈与目录

- Python 3.11–3.13，FastAPI + asyncio；
- SQLAlchemy 2.x async + PostgreSQL 16 + Alembic；
- Jinja2 服务端渲染，无前端构建；
- litellm 多供应商降级；
- 飞书 lark-oapi、钉钉 Stream、SMTP/IMAP、Resend HTTP API。

```text
api/v1/          业务接口 + 配置台 JSON API + Resend webhook
client/          飞书、钉钉、邮件、Resend、简历解析
core/            数据库、容器、锁、日志、路径
factory/         FastAPI 装配、生命周期、调度
model/           ORM 模型
repository/      数据访问
schema/          Pydantic 模型
service/         招聘业务、配置治理、邮件/Resend 入站
web/             配置台页面与模板
migrations/      Alembic
tests/           单元/集成/契约测试
docs/            产品、教程、运维、API
```

## 8. 常用命令

```bash
# 启动
uvicorn core.main:app --host 0.0.0.0 --port 8000

# 测试（本机隔离 PG）
TEST_REQUIRE_LOCAL=1 pytest tests -q --timeout=90

# 迁移
alembic upgrade head
alembic check

# 命令行体检
python scripts/doctor.py
```

## 9. 上线前必须改

- `ENVIRONMENT=prod`
- 设置强随机 `API_TOKEN`、`ADMIN_PASSWORD`
- 清空 `config/positions.yaml` 的 `always_pass_names`
- 数据库换专用账号，口令只放 `.env`，`.env` 权限 `600`
- 纯邮件模式设置 `MAIL_ALLOWED_DOMAINS`，并保持主管绑定需要 HR 确认
- 飞书开通 `im:resource:upload` 并发布应用
- 每个部门主管邮箱、平台 ID、部门群配置齐全
- 跑一遍真实闭环：收简历 → 主管回复 → HR 确认 → 候选人回执
- 配置备份与恢复演练

## 10. 产品边界与非目标

### 10.1 非目标（不是当前产品范围，也不是开发缺陷）

- 完整 ATS 招聘管理系统；
- 独立候选人管理平台；
- 候选人列表管理 UI、候选人详情管理 UI；
- 候选人招聘进度 Kanban 看板；
- 完整招聘生命周期管理、面向 HR 的候选人 CRM；
- 与简历筛选、面试邀约无关的招聘管理功能。

### 10.2 产品范围内仍需完善

- 企业通讯录查询未实现：飞书 open_id、钉钉 userId 需要在平台后台查询后填入；
- 部门只支持新增 / 编辑，暂不支持停用 / 归档；
- 安装向导只提示缺项，不强制拦截；
- 公司 / 组织 / 岗位页面没有两步预演（JSON API 支持 `confirm`）；
- 移动端宽表格可读性仍可优化。

### 10.3 需要外部凭据验证（BLOCKED）

- 飞书 / 钉钉真机消息与群文件；
- Resend 入站 Webhook 与出站发信；
- SMTP / IMAP 真机收发。

这些项目不能用 mock 结果冒充真机成功。文档承诺与代码不一致时，以代码和自动化测试为准；发现不一致请按 [常见问题](docs/guide/常见问题.md) 反馈。
