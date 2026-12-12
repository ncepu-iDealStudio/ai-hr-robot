# 钉钉链路 · 截图清单

《钉钉链路 · 手把手配置》（`docs/guide/钉钉链路_完整配置.md`）里一共 15 个截图位（S1–S15）。
文档已经用占位框写好了「这张图该拍到什么」，图补上之后把占位框换成图片即可。

## 怎么换成真图

1. 把图存到本目录，文件名照下表；
2. 打开 `docs/guide/钉钉链路_完整配置.md`，找到对应的
   `<div class="hr-shot">…</div>` 整块；
3. 换成：

```html
<figure class="hr-figure">
  <img src="../assets/screenshots/dingtalk/01-group-pending.png" alt="群里的待反馈消息" loading="lazy">
  <figcaption>一句话说明这张图在看什么。</figcaption>
</figure>
```

构建脚本会自动把 `docs/assets/screenshots/` 下的图片复制到站点里，不用手动搬。

## 15 张图该拍什么

| # | 文件名 | 拍哪里 | 要拍到什么 | 谁有权限 |
|---|---|---|---|---|
| S1 | `01-group-pending.png` | 钉钉正式群 | 机器人发的「XX部 待反馈 N 份简历」+ zip 附件 | 跑通链路后自截 |
| S2 | `02-dev-console.png` | open-dev.dingtalk.com | 登录后首页，圈出左侧「应用开发」 | 企业管理员 |
| S3 | `03-create-app.png` | 应用开发 → 企业内部应用 | 创建应用表单（名称/描述/图标） | 企业管理员 |
| S4 | `04-robot-form.png` | 应用能力 → 机器人 | 机器人 5 项信息填好的样子 | 企业管理员 |
| S5 | `05-stream-mode.png` | 机器人配置页 | 「消息接收模式」：Stream 选中、HTTP 灰色 | 企业管理员 |
| S6 | `06-permissions.png` | 权限管理 | 三条权限显示「已开通」 | 企业管理员 |
| S7 | `07-version-published.png` | 版本管理与发布 | 当前版本状态为「已发布」 | 企业管理员 |
| S8 | `08-add-robot.png`（待补） | 钉钉客户端 → 群设置 → 机器人 | 添加列表里能看到建好的应用 | 群主 |
| S9 | `09-credentials.png` | 基础信息 → 凭证与基础信息 | Client ID / Client Secret（Secret 点开显示） | 企业管理员 |
| S10 | `10-probe-output.png` | 服务器终端 | `python scripts/dingtalk_probe.py` 的输出，框出「群 ID」「员工工号」 | 部署者 |
| S11 | `11-admin-im-page.png` | 配置台 → 即时消息 | 钉钉区块填好、飞书区块全空 | 部署者（可自行截） |
| S12 | `01-group-pending.png` | 钉钉正式群 | 与 S1 是同一张图 | 同上 |
| S13 | `13-supervisor-reply.png` | 钉钉正式群 | 主管 @机器人 说「录用张三…」，机器人回「已记录」 | 同上 |
| S14 | `14-hr-confirm.png` | 钉钉正式群 | HR 说「确认」→ 机器人回「已发送」 | 同上 |
| S15 | `15-candidate-reply.png` | 候选人邮箱 + 钉钉群 | 邀约邮件正文，以及群里「张三 已确认参加」 | 同上 |

## 打码要求（重要）

对外公开的文档站会直接展示这些图，下面这些内容**必须打码或替换成测试数据**：

- 群成员头像、真实姓名、手机号 → 用测试群或打码
- 候选人真实姓名、手机号、简历内容 → 全部换成「张三 / 13800000000」
- **Client Secret、授权码** → 只留前 2 位，其余涂掉
- 公司真实域名、企业名 → 可保留（本来就是要给客户看的），但内部 IP 不要出现

## 现状

| 状态 | 图位数 | 说明 |
|---|---|---|
| ✅ 已补 | 14 | S1–S7、S9–S15 已入目录并替换进文档 |
| ⏳ 待补 | 1 | S8（群添加机器人）文档中仍是占位框，需群主截一张 `08-add-robot.png` |

S8 补上之前，文档里该处仍是占位框，框内文字已写明要拍到的画面，读者照着也能走完。
