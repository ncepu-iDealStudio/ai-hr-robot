# 快速开始 · 截图清单

对应文档：`docs/guide/快速开始_非技术版.md`。Q1（主管收到的消息）和 Q2（密钥预演弹窗）已补齐，均来自本地 mock 演示环境 + 一次完整闭环试跑。飞书/钉钉渠道的 IM 群消息暂未截（需企业应用 + 测试群），文档已统一改为纯邮件渠道的主管邮件截图。

## 当前状态

| 编号 | 文件名 | 状态 | 备注 |
|---|---|---|---|
| Q1 | `03-supervisor-email.png` | ✅ 已补 | 纯邮件链路，mock 闭环真实产出后套邮件客户端样式 |
| Q2 | `04-preview-confirm.png` | ✅ 已补 | 配置台邮箱页填假密码触发预演，浏览器直接截图 |
| Q1-飞书 | `01-supervisor-feishu.png` | ⏳ 待补 | 需飞书企业应用 + 测试群，文档暂用纯邮件版本 |
| Q1-钉钉 | `02-supervisor-dingtalk.png` | ⏳ 待补 | 需钉钉企业应用 + 测试群，文档暂用纯邮件版本 |

## 替换方式

将图片放入本目录，把文档中对应的 `<div class="hr-shot">…</div>` 整块替换为：

```html
<figure class="hr-figure">
  <img src="../assets/screenshots/quickstart/04-preview-confirm.png" alt="配置台预演结果与确认落盘" loading="lazy">
  <figcaption>先核对预演中的改动键名，再确认落盘。</figcaption>
</figure>
```

重新运行 `python scripts/build_docs_site.py`，构建脚本会自动复制图片。

## 打码与演示数据

- 候选人统一使用虚构姓名和联系方式，不出现真实简历内容。
- 群成员、主管与 HR 使用测试账号，真实头像、手机号和邮箱需要打码。
- Q2 只保留配置键名和变更状态，密钥值必须为空或完全遮挡。
- 不出现真实内网 IP、服务器路径、App Secret、邮箱授权码或 Webhook Secret。
- 建议使用 PNG，宽度 1200–1600px，关键按钮用框标出，一张图只突出一个动作。
