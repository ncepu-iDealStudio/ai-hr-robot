# IT 管理员配置手册

> 目标：装完系统后，由 IT 管理员在 `/admin` 完成预配置，不依赖手改 YAML。<br>
> 入口：`https://<域名>/admin`，口令为 `.env` 的 `ADMIN_PASSWORD`（未设置则配置台拒绝打开）。
>
> **不需要懂编程。** 会打开网页、填表、点保存就够。<br>
> 标有「仅 IT」的步骤需要服务器操作；普通 HR 不需要执行。
>
> 第一次上手可以先看 [快速开始（非技术版）](快速开始_非技术版.md)；本文是逐页配置与验收说明。
>
> **Web 配置台的定位**：在部署阶段完成企业级初始化与个性化配置，不是 ATS，也不是候选人管理后台。
> 本产品聚焦简历筛选与面试邀约自动化；独立候选人列表 / 详情 / 看板 / CRM 不属于当前产品范围。

## 1. 安装前准备

| 准备项 | 说明 | 谁提供 |
|---|---|---|
| 服务器 | Linux（推荐 Ubuntu 22.04+）或 Docker 环境 | IT |
| 域名与 HTTPS | 配置台、Webhook 需要公网 HTTPS | IT |
| PostgreSQL 16 | 生产库；不要用共享测试库 | IT |
| 招聘邮箱 | 收简历 + HR 审批 | 邮箱管理员 |
| HR 邮箱 | 接收审批与告警 | HR |
| 主管邮箱 | 每个部门至少一个 | HR |
| 飞书 / 钉钉应用 | 仅使用 IM 模式时需要 | 企业平台管理员 |
| Resend 账号 | 仅使用 Resend 收发时需要 | IT |
| 大模型 Key | 可选；没有也能用规则筛选 | IT / 采购 |

**先决定渠道：**

- 公司用飞书 → 飞书模式；
- 公司用钉钉 → 钉钉模式；
- 都不用 → 纯邮件模式（仍需配置邮箱）。

## 2. 安装顺序

<div class="hr-steps">
  <div class="hr-step"><div><b>部署服务</b><span>按 [交给 IT 的部署说明](../ops/交给IT的部署说明.md) 安装依赖、建库、迁移、启动。</span></div></div>
  <div class="hr-step"><div><b>设置管理员口令</b><span>在 `.env` 设置 `ADMIN_PASSWORD` 与 `API_TOKEN`，重启服务。</span></div></div>
  <div class="hr-step"><div><b>登录配置台</b><span>打开 `/admin`，用管理员口令登录。</span></div></div>
  <div class="hr-step"><div><b>按安装向导逐项配置</b><span>先公司，再渠道与邮箱，再部门、岗位、模型。</span></div></div>
  <div class="hr-step"><div><b>跑通一条测试闭环</b><span>收简历 → 主管回复 → HR 确认 → 候选人回执。</span></div></div>
  <div class="hr-step"><div><b>上线并备份</b><span>切换 live、清空白名单、配置备份与监控。</span></div></div>
</div>

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-setup.png" alt="安装向导页面" loading="lazy">
  <figcaption>安装向导：列出缺项与「去配置」链接；它只提示，不会阻止保存。</figcaption>
</figure>

## 3. 公司与邮箱

路径：`/admin/company`

| 字段 | 填什么 | 验收 |
|---|---|---|
| 公司名称 | 对外邮件里的公司名 | 保存后在页面回显 |
| HR 姓名 / 称呼 / 联系方式 | 候选人回信时看到的信息 | 面试通知邮件签名正确 |
| 招聘收件邮箱 | 收简历的邮箱 | 给该邮箱发测试邮件能收到 |
| 发件人显示名 | 例如「某某公司 HR」 | 候选人看到的 From 正确 |
| 默认面试地点 | 通知邮件正文 | 测试通知包含地点 |
| 线上会议链接 | 可选 | 为空时通知不出现空行 |
| 回复别名域名 | `reply+token@域名` 兜底路由 | 一般留空 |
| 每日 cron / 时区 | 自动收简历时间 | 与公司作息一致 |

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-company.png" alt="公司与邮箱配置页" loading="lazy">
  <figcaption>公司与邮箱页：保存写入 `config/company.d/company.yaml` 覆盖层，不修改 `positions.yaml`。</figcaption>
</figure>

> 公司资料保存后下一轮任务生效；不需要重启。

## 4. 邮箱配置

路径：`/admin/email`

### 4.1 模式

| 字段 | 值 | 说明 |
|---|---|---|
| `MAIL_MODE` | `live` / `mock` / `off` | 正式必须 `live`；`mock` 只写本地 `.eml` |
| `MAIL_PROVIDER` | `smtp` / `resend` | 出站 |
| `MAIL_INBOUND_PROVIDER` | `imap` / `resend` | 入站 |

### 4.2 SMTP + IMAP

| 字段 | 示例 |
|---|---|
| `SMTP_HOST` | `smtp.company.com` |
| `SMTP_PORT` | `465` |
| `SMTP_USE_SSL` | `true` |
| `SMTP_USER` | `hr@company.com` |
| `SMTP_PASSWORD` | 授权码 |
| `IMAP_HOST` | `imap.company.com` |
| `IMAP_PORT` | `993` |
| `IMAP_USER` | `hr@company.com` |
| `IMAP_PASSWORD` | 授权码 |
| `IMAP_INBOX` | `INBOX` |
| `INBOUND_POLL_SECONDS` | `300` |

### 4.3 Resend

| 字段 | 从哪拿 |
|---|---|
| `RESEND_API_KEY` | Resend 控制台 → API Keys |
| `RESEND_WEBHOOK_SECRET` | Resend 控制台 → Webhooks → Signing Secret |
| `RESEND_FROM` | 已验证域名下的发件地址 |
| `RESEND_API_BASE` | 默认 `https://api.resend.com` |
| `RESEND_RETRY_SECONDS` | 未处理事件重试间隔，默认 30 秒 |

Webhook 地址：

```text
https://<域名>/api/v1/webhooks/resend
```

事件选择 `email.received`。Resend 入站时把 `INBOUND_POLL_SECONDS` 设为 `0`。

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-email.png" alt="邮箱配置页" loading="lazy">
  <figcaption>邮箱页：密钥只显示掩码；留空表示不修改。SMTP / IMAP / Resend 可独立组合。</figcaption>
</figure>

### 4.4 允许域名

`MAIL_ALLOWED_DOMAINS=company.com`：

- 只允许公司域名内的主管 / HR 发指令；
- 陌生发件人不会被执行指令；
- 它是前置过滤，不替代 HR 二次确认。

纯邮件模式建议必设。

## 5. 办公软件三选一

路径：`/admin/im`

| 模式 | 适用 | 必须填 |
|---|---|---|
| 飞书 | 公司用飞书 | `FEISHU_APP_ID`、`FEISHU_APP_SECRET`、`FEISHU_CHAT_ID` 或 `FEISHU_WEBHOOK_URL` |
| 钉钉 | 公司用钉钉 | `DINGTALK_APP_KEY`、`DINGTALK_APP_SECRET`、`HR_DINGTALK_USER_ID`；群 ID 可留空学习 |
| 纯邮件 | 没有 IM | `IM_CHANNEL=email`，不需要 IM 凭证 |

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-im.png" alt="办公软件配置页" loading="lazy">
  <figcaption>办公软件页：三选一。切换后需要重启服务，长连接才会连到新平台。</figcaption>
</figure>

**飞书要点：**

- 建自建应用，开启机器人；
- 压缩包需要 `im:resource:upload` 与发消息权限；
- 权限变更后要发布应用；
- `HR_FEISHU_OPEN_ID` 是 HR 本人的 open_id，不是群 chat_id。

**钉钉要点：**

- 必须建「企业内部应用机器人」，消息接收模式选 Stream；
- 群里必须 @ 机器人，平台才推送；
- 群自定义机器人（webhook）发不了文件、也收不到消息；
- `DINGTALK_CLIENT_ID` 一般等于 AppKey；`DINGTALK_ROBOT_CODE` 留空自动取 Client ID；
- `DINGTALK_HR_CHAT_ID` 是 HR 协调群，留空退回默认群。

**纯邮件要点：**

- 不生成 IM 消息，也不报「主管未绑定 IM」；
- 仍要配置 SMTP / IMAP 或 Resend；
- HR 告警发到 `HR_MAILBOX`。

## 6. 组织与主管

路径：`/admin/org`

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-org.png" alt="组织与主管页面" loading="lazy">
  <figcaption>组织页：一个部门一行；状态列显示授权、当前生效群与在招岗位数。</figcaption>
</figure>

### 6.1 编辑部门

点部门名或「编辑配置」打开右侧抽屉：

| 字段 | 说明 |
|---|---|
| 主管姓名 / 称呼 | 邮件与群消息里的称呼 |
| 邮箱 | 收简历包副本、HR 告警 |
| 飞书 open_id | `ou_` 开头；可留空等自助绑定 |
| 钉钉 userId | 工号 / 数字；可留空 |
| 飞书部门群 ID | `oc_` 开头；可留空 |
| 钉钉部门群 ID | `openConversationId`；可留空 |

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-org-edit.png" alt="部门编辑抽屉" loading="lazy">
  <figcaption>编辑抽屉：飞书与钉钉两套 ID、两套群分开存储；留空不影响主管自助绑定。</figcaption>
</figure>

- 「保存草稿」写入 `config/departments.d/`，立即重载；
- 「删除草稿」恢复 `positions.yaml` 原生值；
- 「解绑主管」清掉运行期绑定，预置值保留；
- 「+ 新增部门」创建新部门草稿。

**当前限制：** 只支持新增 / 编辑，**没有部门停用 / 归档**。需要停用时手工处理配置与数据。

### 6.2 ID 从哪来

当前版本**没有企业通讯录查询接口**，需要在平台后台查：

- 飞书 open_id：飞书开放平台 / 管理后台，`ou_` 开头；
- 钉钉 userId：钉钉管理后台通讯录，通常是数字 / 工号；
- 部门群 ID：飞书 `oc_...`；钉钉 `openConversationId`。

查不到就留空，让主管说「绑定技术部」，HR 确认后生效。

## 7. 岗位与筛选

路径：`/admin/positions`

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-positions.png" alt="岗位与筛选页面" loading="lazy">
  <figcaption>岗位页：关键词、硬性条件、权重、阈值、启停；高级 JSON 不懂就别动。</figcaption>
</figure>

每个岗位可编辑：

- 名称、部门、人数、岗位描述；
- 关键词：简历未写应聘岗位时用于归位；
- 及格线：低于阈值视为未通过；
- 筛选规则 JSON：`hard_conditions`、`weighted`、`semantic_weight`、`always_pass_names`。

保存写入 `config/positions.d/<code>-<hash>.yaml`，同 code 覆盖主配置。

> 上线前清空 `always_pass_names`；那是测试白名单。

## 8. 大模型

路径：`/admin/models`

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-models.png" alt="大模型配置页面" loading="lazy">
  <figcaption>模型页：多供应商、Base URL、模型、Key、优先级、启停；保存后自动探测一次连通性。</figcaption>
</figure>

- 支持多供应商与降级链；
- Key 不回传浏览器；掩码提交表示不修改；
- 保存后自动探测一次连通性；
- 没有 Key 时把 `LLM_MODE` 设为 `off` 或保持 `auto`，系统退回规则筛选。

## 9. 系统体检与安装向导

<figure class="hr-figure">
  <img src="../assets/screenshots/admin-index.png" alt="系统体检页面" loading="lazy">
  <figcaption>系统体检：正常 / 待处理 / 不通过分组；失败项优先排在前面。</figcaption>
</figure>

- `/admin/setup`：缺项清单 + 去配置链接；
- `/admin`：数据库、口令、IM 凭证、HR 邮箱、发信、模型、筛选白名单等检查；
- **安装向导只提示，不强制拦截**；上线前必须自己确认红色项清零。

配置目标与实现状态是两件事：企业通讯录查询、部门停用 / 归档、安装向导强制闸门、
公司 / 组织 / 岗位页面两步预演仍未实现，逐项状态见 [产品边界与安全](../product/产品边界与安全.md)。

## 10. 生效规则

| 改动 | 生效方式 |
|---|---|
| 模型供应商、系统参数、IM / 邮箱连接 | 保存后重建容器，立即生效 |
| 公司资料、部门主管、岗位规则 | 保存后 `sync_config`，下一轮任务生效 |
| `IM_CHANNEL` 切换平台 | **重启服务**，长连接才会连新平台 |
| 数据库地址、端口 | 重启服务 |

页面状态带显示「已生效 / 待重启 / 生效状态未知」，以它为准。

## 11. 审计与撤销

- 每次保存写 `config_audits`：分区、键名、原因、操作者、前后 revision；
- 不记录密钥值；
- 模型、系统参数支持撤销上次保存；
- 组织通过「删除草稿」恢复；
- 邮箱 / 办公软件页不支持一键撤销。

## 12. 备份与恢复

- 配置：每次保存前备份到 `var/backup/env/`，保留最近 20 份；
- 数据库：每日 `pg_dump`，至少保留 14 天；
- 简历原件：`var/resumes/`、`var/packages/`；
- 恢复前先停应用，恢复后跑迁移与健康检查。

完整命令见 [备份与恢复](../ops/备份与恢复.md)。

## 13. 上线检查清单

- [ ] `ENVIRONMENT=prod`
- [ ] `API_TOKEN`、`ADMIN_PASSWORD` 已设强随机值
- [ ] `config/positions.yaml` 的 `always_pass_names` 已清空
- [ ] 数据库使用专用账号，口令只在 `.env`
- [ ] `.env` 权限 `600`
- [ ] 邮箱 `MAIL_MODE=live`，发信 / 收信均已测试
- [ ] `HR_MAILBOX` 可收信，HR 能收到审批
- [ ] 每个部门主管邮箱已填
- [ ] 纯邮件模式已设置 `MAIL_ALLOWED_DOMAINS`
- [ ] 飞书 `im:resource:upload` 已授权并发布
- [ ] 钉钉机器人 Stream 在线，群里 @ 能收到回执
- [ ] `/livez`、`/health`、`/admin` 可访问
- [ ] 已跑通一条真实闭环
- [ ] 备份与恢复演练完成
- [ ] 日志写入与轮转正常

## 14. 常见故障

| 现象 | 先查 |
|---|---|
| `/health` 503 | 数据库连接、`DATABASE_URL` |
| `/admin` 打不开 | `ADMIN_PASSWORD` 是否设置、服务是否启动 |
| 保存后不生效 | 是否需要重启；看页面状态带 |
| 确认保存提示令牌过期 | 超过 5 分钟，或多 worker |
| 钉钉不响应 | 是否 @ 机器人、Stream 是否在线 |
| 飞书文件发不出 | `im:resource:upload` |
| Resend 401 | Webhook Secret、原始 body |
| 测试卡住 | 本机 PG、`TEST_REQUIRE_LOCAL=1`、`--timeout=90` |

更多见 [故障排查](../ops/故障排查.md)。
