# 纯邮件链路 · 截图清单

《纯邮件链路 · 手把手配置》（`docs/guide/纯邮件模式教程.md`）里一共 10 个截图位（S1–S10）。
文档已经用占位框写好了「这张图该拍到什么」，图补上之后把占位框换成图片即可。

## 怎么换成真图

1. 把图存到本目录，文件名照下表；
2. 打开 `docs/guide/纯邮件模式教程.md`，找到对应的 `<div class="hr-shot">…</div>` 整块；
3. 换成：

```html
<figure class="hr-figure">
  <img src="../assets/screenshots/email/01-supervisor-pending.png" alt="主管收到的待反馈邮件" loading="lazy">
  <figcaption>一句话说明这张图在看什么。</figcaption>
</figure>
```

构建脚本会自动把 `docs/assets/screenshots/` 下的图片复制到站点里，不用手动搬。

## 10 张图该拍什么

| # | 文件名 | 拍哪里 | 要拍到什么 | 谁有权限 |
|---|---|---|---|---|
| S1 | `01-supervisor-pending.png` | 主管邮箱 | 「XX部 待反馈 N 份简历」+ zip 附件（这封就是「回复一下」的入口） | 跑通链路后自截 |
| S2 | `02-enable-imap.png` | 邮箱网页版设置 | IMAP/SMTP 服务已开启 | 邮箱管理员 |
| S3 | `03-auth-code.png` | 邮箱设置 → 生成授权码 | 验证后给出的授权码 + 复制按钮 | 邮箱管理员 |
| S4 | `04-admin-mail-page.png` | 配置台 → 邮箱 | SMTP/IMAP 填好、HR 邮箱与域名已填、Resend 区空 | 部署者（可自行截） |
| S5 | `05-supervisor-email-field.png` | 配置台 → 组织与主管 → 部门抽屉 | 主管姓名、邮箱（简历包抄送） | 部署者（可自行截） |
| S6 | `06-poll-log.png` | 服务器日志 | `mail.live.polled`（含 count / last_uid） | 部署者 |
| S7 | `01-supervisor-pending.png` | 主管邮箱 | 与 S1 是同一张图 | 同上 |
| S8 | `08-reply-thread.png` | 主管邮箱 | 点「回复」写指令（标题带 Re:）+ HR 收到的待确认通知 | 同上 |
| S9 | `09-hr-confirm-invite.png` | HR 邮箱 + 候选人邮箱 | HR 回「确认」，候选人收到邀约邮件 | 同上 |
| S10 | `10-candidate-reply-updated.png` | 候选人邮箱 + 主管邮箱 | 候选人回「参加」，主管收到状态更新 | 同上 |

## 打码要求（重要）

- 候选人真实姓名、手机号、简历内容 → 全部换成「张三 / 13800000000」
- **邮箱授权码、SMTP/IMAP 密码** → 只留前 2 位，其余涂掉
- 真实面试时间、真实岗位薪资 → 可留（无敏感性），但内部 IP 不要出现

## 现状

| 状态 | 图位数 | 说明 |
|---|---|---|
| ✅ 已补 | 10 | S1–S10 全部入目录并替换进文档 |
| — | — | S7 直接复用 S1 的 `01-supervisor-pending.png` |

10 个图位均已补齐并替换进文档。
