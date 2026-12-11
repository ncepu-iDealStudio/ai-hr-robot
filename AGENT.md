# AGENT.md｜边界、环境、配置与开发纪律

> 给接手的人和 AI 看的硬约束。改代码前先读这一页。

---

## 1. 产品边界

**产品定位**：面向企业的 **AI 简历筛选与面试邀约自动化系统**，只聚焦两条核心闭环：

1. **简历筛选自动化**：收简历 → 解析 → 按岗位规则筛选 → 输出结果 → 通知相关人员；
2. **面试邀约自动化**：主管反馈 → HR 审批 → 通过企业启用的渠道发送邀约 → 处理确认/改期/放弃。

**仍然不做（非目标，不是缺陷）**：

| 看起来该做 | 为什么不做 |
|---|---|
| 完整 ATS / 招聘管理系统 | 产品只做简历筛选与面试邀约自动化 |
| 独立候选人列表 UI / 详情 UI / 招聘看板 / 候选人 CRM | 不属于当前产品范围；候选人相关能力通过邮件、IM 和只读 API 使用 |
| 笔试、测评、面试官评价、人才库 | 不属于当前产品范围 |
| 候选人自助选时门户 | 候选人只收发邮件 |
| 自动替主管决定面试时间 | 时间必须来自主管 |
| 给淘汰者自动发感谢信 | 只记状态与事件 |
| 未授权批量抓取企业通讯录 | 当前未实现通讯录查询；ID 在平台后台查询后填写 |
| 关闭 HR 审批闸门/邮件验签来“跑通” | 安全边界，不允许 |

`/admin` 是**部署与配置台**：企业基本信息、组织、岗位、主管、LLM、飞书/钉钉、邮件、流程与安全设置。
它不是业务前端，也不是 ATS；业务界面仍是飞书/钉钉对话与邮件。

## 2. 环境要求

| 项 | 要求 |
|---|---|
| Python | 3.11 – 3.13 |
| 数据库 | PostgreSQL 16（开发/测试/生产统一） |
| 飞书 | 自建应用；`im:message`、文件上传/下载、通讯录（按需） |
| 钉钉 | 企业内部应用机器人 + Stream 模式 |
| 邮箱 | SMTP + IMAP，或 Resend 出站/入站 |
| 系统库 | `libmagic1`、`poppler-utils` |

三种外部依赖都有三态/多态开关：

| 变量 | 取值 | 含义 |
|---|---|---|
| `IM_CHANNEL` | `feishu` / `dingtalk` / `email` | 当前主平台；`email` 是纯邮件模式 |
| `FEISHU_MODE` / `DINGTALK_MODE` | `mock` / `live` | 是否真调 IM API |
| `MAIL_MODE` | `mock` / `live` / `off` | 邮件三态 |
| `MAIL_PROVIDER` | `smtp` / `resend` | 出站 |
| `MAIL_INBOUND_PROVIDER` | `imap` / `resend` | 入站 |
| `LLM_MODE` | `auto` / `live` / `off` / `local` | 模型模式 |

## 3. 配置分层

| 层 | 文件 | 谁改 |
|---|---|---|
| 密钥/基础设施 | `.env` | IT 管理员，配置台逐键写入 |
| 公司/HR/邮箱/调度 | `config/company.d/company.yaml` | 配置台「公司与邮箱」 |
| 部门/主管 | `config/positions.yaml` + `config/departments.d/` | HR/IT；配置台写草稿 |
| 岗位/筛选 | `config/positions.yaml` + `config/positions.d/` | HR/IT；配置台写草稿 |
| 运行态 | PostgreSQL | 业务代码；页面只读展示 |

**不要**整份重写 `.env` 或 `positions.yaml`；配置台采用逐键替换、备份、原子写。
`config/company.d/`、`config/departments.d/`、`config/positions.d/_pending/` 是运行期状态，不进版本库。

## 4. 分层与开发纪律

| 层 | 允许 | 禁止 |
|---|---|---|
| `api/` | 参数解析、依赖注入、返回 schema | 业务判断、拼 SQL |
| `service/` | 编排用例、调 repository/client | 直接写 SQL、直接拼 HTTP |
| `repository/` | 单聚合根数据访问 | 调外部 API、跨聚合编排 |
| `client/` | 封装外部系统并归一化 | 碰数据库、写业务规则 |
| `model/` | 表结构与枚举 | 业务逻辑 |

四条硬纪律：

1. **异常隔离**：单步失败不阻断整轮；
2. **测试先行**：外部服务全部 mock，pytest 离线可跑（数据库除外）；
3. **幂等防重**：重复投递/重复回执只处理一次；
4. **时间统一 naive UTC**，展示转 `Asia/Shanghai`。

## 5. 机器人判定规则

1. 时间只来自主管；
2. 缺信息只追问，不猜；
3. 姓名必须在本轮名单里接地；
4. 改期必须主管点头；
5. 重复投递不覆盖，只追加事件。

## 6. 状态机

```text
received → parsed → screened_rejected（终点）
                  → screened_passed → dispatched → supervisor_feedback
                  → interview_pending_confirm → interview_notified
                  → rescheduled / declined / completed
```

约束：枚举冻结；淘汰者止步；未归位停在 `received`。

## 7. 配置台写路径

- 模型/系统参数/IM/邮箱：`config_validate` → `config_service.preview` → 确认 → `config_service.save`
  → 备份 → 原子写 → 审计 → `reload_container`；
- 公司：`config_admin.write_company_overlay` → 备份 → 原子写 → 审计 → `sync_config`；
- 部门/岗位：写 `departments.d/` / `positions.d/` 草稿 → `sync_config`；
- 所有密钥 GET 只返回掩码；留空/掩码表示不修改。

**生效规则**：模型/系统/连接保存后重建容器；公司/部门/岗位下一轮生效；
`IM_CHANNEL` 切换必须重启长连接。

## 8. 测试

```bash
TEST_REQUIRE_LOCAL=1 pytest tests -q --timeout=90
alembic upgrade head && alembic check
ruff check .
```

- 只允许本机/容器内独占的 `*_test` / `*_e2e` 数据库；
- 不要并发跑多个 pytest；
- 不要用共享远程库做 `TRUNCATE`；
- 测试名不得重复（同名函数会被静默覆盖）。

## 9. 已知限制

| 项 | 现状 |
|---|---|
| 单进程调度 | APScheduler 内存 job store；多副本需共享 job store |
| 钉钉 | 群消息必须 @；断线消息不可补拉 |
| 飞书 | 文件上传需 `im:resource:upload` |
| Resend | 真机需域名、API Key、Webhook Secret、公网 HTTPS |
| 企业目录查询 | 需平台管理员 scope，未配置时 BLOCKED |
| 测试库 | 必须本机/容器；远程共享库会互相 TRUNCATE |

## 10. 文档地图

| 文件 | 内容 |
|---|---|
| `README.md` | 产品优先的项目入口、两条部署路径、角色导航 |
| `docs/index.md` | 文档站首页（产品门户） |
| `docs/product/产品介绍.md` | 定位、适合谁、核心能力、边界 |
| `docs/product/核心功能.md` | 收、筛、派、听、审、记 |
| `docs/product/业务流程.md` | 闭环、审批闸门、异常分支 |
| `docs/product/使用场景.md` | 飞书 / 钉钉 / 纯邮件 / 试跑 |
| `docs/product/产品边界与安全.md` | 未实现能力、密钥、隐私、审计 |
| `docs/guide/快速开始_非技术版.md` | HR/主管从登录到试跑 |
| `docs/guide/HR日常使用手册.md` | 按任务组织的 HR 操作 |
| `docs/guide/部门主管使用手册.md` | 一句话回复、绑定、渠道差异 |
| `docs/guide/IT管理员配置手册.md` | IT 专属清单：准备、生效、审计、备份与故障转交 |
| `docs/guide/纯邮件模式教程.md` | 无 IM 公司的完整闭环 |
| `docs/guide/常见问题.md` | 按现象排查 |
| `docs/ops/交给IT的部署说明.md` | 给 IT 的一页生产部署交接说明 |
| `docs/ops/deployment.md` | Linux / Docker、TLS、上线 |
| `docs/ops/PostgreSQL运维.md` | 建库、迁移、连接、常见错误 |
| `docs/ops/备份与恢复.md` | 数据库 / 配置 / 文件 / 演练 |
| `docs/ops/故障排查.md` | 按链路定位 |
| `docs/ops/Resend邮件链路.md` | Resend 入站/出站 |
| `docs/API.md` | 接口清单与示例 |
| `scripts/build_docs_site.py` | 生成 MkDocs 站点源、复制资源、改写链接 |
| `docs/改动记录.md` | 开发日志 |
| `docs/ops/UNATTENDED_EXECUTION_LOG.md` | 历史交付执行记录 |
