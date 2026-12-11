---
hide:
  - navigation
  - toc
---

<div class="hr-home">

<section class="hr-hero">
  <div>
    <span class="hr-eyebrow">AI-HR · 简历筛选与面试邀约自动化</span>
    <h1 class="hr-title">让简历筛选与面试邀约，<br><em>自动跑起来</em></h1>
    <p class="hr-sub">
      面向企业：简历进入后自动解析、按岗位规则筛选、按部门分发；
      主管给出名单和时间，HR 确认后系统完成面试邀约与回执。
      只做这两条核心闭环，不做完整 ATS 或候选人管理平台。
    </p>
    <div class="hr-actions">
      <a class="hr-btn hr-btn--primary" href="product/">了解产品</a>
      <a class="hr-btn" href="guide/quick-start/">5 分钟快速开始</a>
      <a class="hr-btn hr-btn--ghost" href="ops/it-handoff/">部署系统</a>
      <button class="hr-btn hr-btn--ghost" type="button" data-hr-search>搜索文档</button>
    </div>
    <div class="hr-meta">
      <span>简历筛选自动化</span>
      <span>面试邀约自动化</span>
      <span>Web 配置台用于部署</span>
    </div>
  </div>
  <aside class="hr-panel" aria-label="两条核心闭环示意">
    <div class="hr-panel-head">
      <strong>两条闭环，六个动作</strong>
      <span class="hr-live">核心业务</span>
    </div>
    <div class="hr-panel-step"><span class="hr-panel-num">1</span><div><b>收简历</b><small>招聘邮箱、群文件或本地脚本进入系统</small></div></div>
    <div class="hr-panel-step"><span class="hr-panel-num">2</span><div><b>解析与筛选</b><small>规则先兜底，大模型补充语义判断</small></div></div>
    <div class="hr-panel-step"><span class="hr-panel-num">3</span><div><b>筛选结果分发</b><small>文字摘要 + 简历压缩包，发给对应主管</small></div></div>
    <div class="hr-panel-step"><span class="hr-panel-num">4</span><div><b>主管反馈</b><small>一句人话给出名单、时间或淘汰结论</small></div></div>
    <div class="hr-panel-step"><span class="hr-panel-num">5</span><div><b>HR 确认</b><small>面试通知先挂草稿，确认后才真正发送</small></div></div>
    <div class="hr-panel-step"><span class="hr-panel-num">6</span><div><b>邀约与回执</b><small>发送面试邀约，处理确认、改期或放弃</small></div></div>
  </aside>
</section>

<section class="hr-section">
  <div class="hr-kicker">先看边界</div>
  <h2>它是什么，不是什么</h2>
  <div class="hr-grid hr-grid--2">
    <div class="hr-card">
      <span class="hr-role-tag">它是</span>
      <h3>两条自动化闭环</h3>
      <p>简历筛选自动化 + 面试邀约自动化。Web 配置台负责部署阶段的企业初始化与个性化配置。</p>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">它不是</span>
      <h3>不是 ATS，不是候选人管理平台</h3>
      <p>不提供独立候选人列表 / 详情 / 看板 / CRM，也不做完整招聘生命周期管理。这些是产品非目标，不是当前版本的开发缺陷。</p>
    </div>
  </div>
  <div class="hr-callout">
    <div><strong>能力分级与实现状态分开看</strong>「核心业务 / 部署配置 / 运维能力 / 非目标」是产品定位；是否已实现、是否真机验证，另见 <a href="product/boundaries/">产品边界与安全</a> 的能力矩阵。</div>
  </div>
</section>

<section class="hr-section">
  <div class="hr-kicker">按角色进入</div>
  <h2>你现在是谁？</h2>
  <p class="hr-section-lead">不需要先读技术文档。选择你的角色，直接看要做的事。</p>
  <div class="hr-grid hr-grid--4">
    <div class="hr-card hr-role hr-role--hr">
      <span class="hr-role-tag">公司负责人</span>
      <h3>判断值不值得用</h3>
      <p>产品解决什么问题、适合什么公司、哪些事它不做。</p>
      <a href="product/">看产品介绍 →</a>
    </div>
    <div class="hr-card hr-role hr-role--hr">
      <span class="hr-role-tag">HR</span>
      <h3>把每天的事做完</h3>
      <p>确认面试通知、处理改期、跟进主管和候选人。</p>
      <a href="guide/hr-daily/">看 HR 日常手册 →</a>
    </div>
    <div class="hr-card hr-role hr-role--supervisor">
      <span class="hr-role-tag">部门主管</span>
      <h3>只说一句话</h3>
      <p>收到简历包后，回名单、时间或淘汰结论即可。</p>
      <a href="guide/supervisor/">看主管手册 →</a>
    </div>
    <div class="hr-card hr-role hr-role--it">
      <span class="hr-role-tag">IT 管理员</span>
      <h3>装好、配好、能恢复</h3>
      <p>部署、邮箱、飞书 / 钉钉、部门、岗位、模型与备份。</p>
      <a href="guide/it-admin/">看 IT 配置手册 →</a>
    </div>
  </div>
</section>

<section class="hr-section">
  <div class="hr-kicker">核心业务</div>
  <h2>六个动作，组成两条核心闭环</h2>
  <p class="hr-section-lead">简历筛选自动化：收、筛、分发；面试邀约自动化：主管反馈、HR 审批、邀约回执。</p>
  <div class="hr-grid">
    <div class="hr-card">
      <span class="hr-role-tag">01 / 收</span>
      <h3>多入口收简历</h3>
      <p>IMAP 邮箱、Resend 入站、飞书 / 钉钉群文件、本地导入脚本都可以。</p>
      <a href="product/features/">了解收简历 →</a>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">02 / 筛</span>
      <h3>规则 + 大模型双路筛选</h3>
      <p>硬性条件先淘汰，加权项与语义分再排序；没有模型 Key 也能跑规则。</p>
      <a href="product/features/">了解筛选 →</a>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">03 / 派</span>
      <h3>按部门打包分发</h3>
      <p>文字摘要 + 简历 ZIP 发到部门群、主管私聊或主管邮箱。</p>
      <a href="product/flow/">看业务闭环 →</a>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">04 / 听</span>
      <h3>主管自然语言反馈</h3>
      <p>「通知张三、李四，下周三下午 14:00 面试」即可，不需要表单。</p>
      <a href="guide/supervisor/">看主管怎么说 →</a>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">05 / 审</span>
      <h3>HR 审批闸门</h3>
      <p>主管提出安排只生成草稿；HR 明确确认后才给候选人发正式邮件。</p>
      <a href="product/boundaries/">看安全边界 →</a>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">06 / 记</span>
      <h3>状态、事件与留痕</h3>
      <p>候选人状态、消息、事件、配置审计都能追溯，出问题查得到。</p>
      <a href="product/features/">了解留痕 →</a>
    </div>
  </div>
</section>

<section class="hr-section">
  <div class="hr-kicker">与 ATS 的区别</div>
  <h2>它不替代 ATS，也不做 ATS 的活</h2>
  <p class="hr-section-lead">已经有 ATS 的公司，可以把它当成筛选与邀约之间的自动化层；没有 ATS 的公司，也不需要为了用它先买一套 ATS。</p>
  <table>
    <thead><tr><th>维度</th><th>传统 ATS</th><th>AI-HR</th></tr></thead>
    <tbody>
      <tr><td>核心目标</td><td>管理完整招聘生命周期</td><td>自动化简历筛选与面试邀约</td></tr>
      <tr><td>主要用户</td><td>HR、面试官、招聘经理</td><td>HR、部门主管、候选人（只收邮件）</td></tr>
      <tr><td>候选人界面</td><td>候选人门户、状态跟踪、人才库</td><td>不提供候选人门户；候选人只收邮件</td></tr>
      <tr><td>管理界面</td><td>候选人列表、详情、看板、流程</td><td>部署与配置台，不是业务管理后台</td></tr>
      <tr><td>与现有系统</td><td>通常是招聘主系统</td><td>可与邮箱、飞书、钉钉共存；不要求替换 ATS</td></tr>
    </tbody>
  </table>
</section>

<section class="hr-section">
  <div class="hr-kicker">部署配置</div>
  <h2>Web 配置台：部署阶段完成企业初始化</h2>
  <p class="hr-section-lead">不同企业的组织、岗位、主管、模型和办公环境不同。配置台用于把这些差异一次性配置好，而不是给 HR 做日常候选人管理。</p>
  <div class="hr-grid hr-grid--2">
    <div class="hr-card">
      <span class="hr-role-tag">企业与环境</span>
      <h3>公司、组织、人员</h3>
      <p>企业基本信息、部门、岗位、主管姓名 / 邮箱 / 平台 ID / 部门群。</p>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">规则与模型</span>
      <h3>岗位规则、LLM</h3>
      <p>关键词、硬性条件、权重、阈值；模型供应商、Base URL、Key、优先级、探测。</p>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">办公与邮件</span>
      <h3>飞书 / 钉钉 / 纯邮件</h3>
      <p>渠道模式与凭证、SMTP / IMAP / Resend、允许域名、HR 告警邮箱。</p>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">流程与安全</span>
      <h3>流程参数、审计、体检</h3>
      <p>调度、确认时限、保留期、密钥掩码、配置审计、系统健康检查与备份。</p>
    </div>
  </div>
  <div class="hr-callout hr-callout--warn">
    <div><strong>配置目标不等于全部已实现</strong>企业通讯录查询、部门停用 / 归档、安装向导强制闸门、公司 / 组织 / 岗位页面的两步预演仍未实现；逐项状态见 <a href="product/boundaries/">能力矩阵</a>。</div>
  </div>
</section>

<section class="hr-section">
  <div class="hr-kicker">明确不提供</div>
  <h2>这些是产品非目标，不是开发缺陷</h2>
  <div class="hr-grid hr-grid--2">
    <div class="hr-card"><span class="hr-role-tag">非目标</span><h3>完整 ATS / 招聘管理系统</h3><p>不做完整招聘生命周期，不与 ATS 正面竞争。</p></div>
    <div class="hr-card"><span class="hr-role-tag">非目标</span><h3>候选人管理平台</h3><p>不提供独立候选人列表、详情、招聘进度看板或候选人 CRM。</p></div>
    <div class="hr-card"><span class="hr-role-tag">非目标</span><h3>笔试、测评、面试官评价、人才库</h3><p>这些属于 ATS 能力，不是本产品的筛选与邀约闭环。</p></div>
    <div class="hr-card"><span class="hr-role-tag">非目标</span><h3>候选人自助门户与自动决策</h3><p>候选人只收邮件；系统不替主管定时间，也不替 HR 做录用决策。</p></div>
  </div>
</section>

<section class="hr-section">
  <div class="hr-kicker">渠道选择</div>
  <h2>没有飞书和钉钉，也能完整跑</h2>
  <p class="hr-section-lead">渠道只改变沟通方式，不改变筛选、审批和候选人邮件闭环。</p>
  <div class="hr-grid">
    <div class="hr-card">
      <span class="hr-role-tag">飞书</span>
      <h3>群机器人 + 应用身份</h3>
      <p>摘要和压缩包进部门群；需要开通文件上传权限。</p>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">钉钉</span>
      <h3>企业内部应用 + Stream</h3>
      <p>群里必须 @ 机器人；断线期间的消息不可补拉。</p>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">纯邮件</span>
      <h3>不连接任何 IM</h3>
      <p>主管、HR、候选人全部用邮箱；HR 告警也发到 HR 邮箱。</p>
      <a href="guide/email-only/">看纯邮件教程 →</a>
    </div>
  </div>
</section>

<section class="hr-section">
  <div class="hr-kicker">真实界面</div>
  <h2>配置台不是命令行</h2>
  <p class="hr-section-lead">公司、部门、岗位、邮箱、模型都在同一个后台完成；密钥只写配置文件，页面只显示掩码。</p>
  <figure class="hr-figure">
    <img src="assets/screenshots/admin-index.png" alt="系统体检页面：正常 11 项、待处理 1 项、不通过 0 项" loading="lazy">
    <figcaption>系统体检页：缺什么、在哪修、是否已生效，一页看完。截图来自演示环境，邮箱与公司均为虚构数据。</figcaption>
  </figure>
</section>

<section class="hr-section">
  <div class="hr-kicker">开始使用</div>
  <h2>三条路径，选一条走</h2>
  <div class="hr-grid">
    <div class="hr-card">
      <span class="hr-role-tag">我想先看看</span>
      <h3>5 分钟了解闭环</h3>
      <p>不装系统，先看产品介绍和业务流程，判断是否适合公司。</p>
      <a href="product/flow/">看业务流程 →</a>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">我要试运行</span>
      <h3>本机 5 分钟跑起来</h3>
      <p>用 mock 邮件模式，不接真实邮箱，先把配置台走一遍。</p>
      <a href="guide/quick-start/">快速开始 →</a>
    </div>
    <div class="hr-card">
      <span class="hr-role-tag">我要正式上线</span>
      <h3>Linux / Docker 部署</h3>
      <p>数据库、TLS、邮箱、Resend、健康检查、备份与回滚。</p>
      <a href="ops/it-handoff/">交给 IT 的部署说明 →</a>
    </div>
  </div>
</section>

<div class="hr-cta">
  <div>
    <h2>先跑通一条闭环，再决定怎么扩展</h2>
    <p>建议从纯邮件模式或 mock 模式开始，确认主管和 HR 都收到正确消息后，再切到真实渠道。</p>
  </div>
  <a class="hr-btn" href="guide/quick-start/">开始快速配置</a>
</div>

</div>
