# 飞书链路教程 · 截图清单

对应文档：`docs/guide/飞书链路_完整配置.md`（站内地址 `/guide/feishu-setup/`）

## 怎么补图

1. 按下面的文件名把截图放进本目录，例如 `S02-开发者后台入口.png`；
2. 打开 `docs/guide/飞书链路_完整配置.md`，把对应的占位块

   ```html
   <div class="hr-shot">
     <b>截图位 S2</b>
     <span>open.feishu.cn 首页右上角，圈出「开发者后台」入口</span>
   </div>
   ```

   换成

   ```html
   <figure class="hr-figure">
     <img src="../assets/screenshots/feishu/S02-开发者后台入口.png" alt="飞书开发者后台入口" loading="lazy">
     <figcaption>open.feishu.cn 首页右上角，点「开发者后台」。</figcaption>
   </figure>
   ```

3. 重新构建：`python scripts/build_docs_site.py`（构建脚本会自动把图片复制进站点）。

## 截图要求

- 打码：**所有真实姓名、邮箱、手机号、真 App Secret 一律打码**，示例值可以保留；
- 尺寸：宽度 1200–1600px 即可，浏览器窗口不要拉太宽（内容会显得很小）；
- 圈重点：关键按钮用红框圈一下，一张图只圈 1 处；
- 格式：PNG，单张控制在 300KB 以内。

## 清单（15 张）

| 编号 | 建议文件名 | 要拍到的画面 | 从哪进 | 状态 |
|---|---|---|---|---|
| S1 | `01-group-pending.png` | 机器人发的「XX部 待反馈 N 份简历」消息，带摘要与 zip 附件 | 测试群 | ✅ 已补 |
| S2 | `S02-开发者后台入口.png` | open.feishu.cn 首页右上角，圈出「开发者后台」 | 飞书开放平台 | ✅ 已补 |
| S3 | `S03-创建自建应用.png` | 「创建企业自建应用」表单，已填名称/描述/图标 | 开发者后台 | ✅ 已补 |
| S4 | `S04-凭证与基础信息.png` | App ID 与 App Secret 两栏，Secret 点开显示（Secret 要打码） | 应用详情 → 凭证与基础信息 | ✅ 已补 |
| S5 | `S05-添加机器人能力.png` | 「添加应用能力」列表里机器人卡片的「添加」按钮 | 应用详情 → 添加应用能力 | ✅ 已补 |
| S6 | `S06-三条权限.png` | 权限管理页，三条权限已勾选、显示已开通 | 应用详情 → 权限管理 | ✅ 已补 |
| S7 | `S07-长连接事件订阅.png` | 订阅方式选中「使用长连接接收事件」，事件列表含 `im.message.receive_v1` | 应用详情 → 事件与回调 | ✅ 已补 |
| S8 | `S08-创建版本发布.png` | 创建版本表单 + 提交后「等待管理员审核」状态 | 版本管理与发布 | ✅ 已补 |
| S9 | `S09-群添加机器人.png` | 群设置 → 群机器人 → 添加列表里能看到该应用 | 测试群 | ✅ 已补 |
| S10 | `S10-chat_id获取.png` | API 调试台 `im.v1.chat.list` 返回结果，框出 chat_id | open.feishu.cn/api-explorer | ✅ 已补 |
| S11 | `11-admin-im-page.png` | 配置台「即时消息」页，飞书区块已填、钉钉区块留空 | 配置台 `/admin/im` | ✅ 已补 |
| S12 | `12-ws-log.png` | 长连接窗口：connecting → 收到消息时 `[WS] message from ou_…` | 服务器命令行 | ✅ 已补 |
| S13 | `01-group-pending.png` | 同 S1，与 S1 是同一张图 | 测试群 | ✅ 已补 |
| S14 | `14-group-confirm.png` | HR 说「确认」→ 机器人回「已发送」的完整对话 | 测试群 | ✅ 已补 |
| S15 | `15-candidate-reply.png` | 候选人收到的邀约邮件 + 回群里的状态更新 | 候选人邮箱 / 测试群 | ✅ 已补 |

## 进度

- 已完成：**15 / 15**，文档中所有截图位均已换成真实截图
- S13 直接复用 S1 的 `01-group-pending.png`

> 15 个图位均已补齐，文档中没有剩余占位框。
