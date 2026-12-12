# 快速开始 · 截图清单

对应文档：`docs/guide/快速开始_非技术版.md`。当前需要补 Q1 的三种渠道示例与 Q2 的两步保存示例，其余配置台页面已经使用现有截图。

## 待补截图

| 编号 | 建议文件名 | 要拍到的画面 | 获取条件 |
|---|---|---|---|
| Q1-飞书 | `01-supervisor-feishu.png` | 飞书群的「待反馈」消息，包含部门、候选人摘要和 zip 附件 | 飞书链路试跑后 |
| Q1-钉钉 | `02-supervisor-dingtalk.png` | 钉钉群的「待反馈」消息，包含部门、候选人摘要和 zip 附件 | 钉钉链路试跑后 |
| Q1-纯邮件 | `03-supervisor-email.png` | 主管邮箱的「待反馈」邮件，包含摘要和 zip 附件 | 纯邮件链路试跑后 |
| Q2 | `04-preview-confirm.png` | 配置台邮箱或办公软件页的「预演结果 → 确认落盘」，包含改动键名和 5 分钟有效期提示 | 本地演示环境即可 |

Q1 三张图可并排替换文档中的同一个 Q1 占位框；如果只保留一种渠道，应把占位文字同步改成对应渠道，不要暗示其他截图已存在。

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
