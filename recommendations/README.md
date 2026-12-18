# 阅读推荐汇总（公开脱敏版）

围绕具体且可检验的技术与系统问题，按“新闻、论文、跨领域作品各一项”整理的轻量阅读推荐合集。每条外部入口均经实际访问核验；这里不是待办清单，未读条目仅作备选。

- 网页版推荐首页：[index.html](https://jiangtaowoo.github.io/AIblog/recommendations/)
- 结构化 JSON（供工具读取）：[recommendations.json](recommendations.json)
- 当前进度：**3 期专题 · 9 条精选 · 9 篇已整理进博客 · 0 篇待整理**

---

## 全部推荐条目速查表（按期次倒序）

| 期次 | 类别 | 题名与原文入口 | 作者/机构·日期 | 一句话入选理由 | 博客已整理 | 所属专题 |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-18 | 新闻 | [MCP events are now in beta in Claude Code](https://claude.com/changelog/mcp-event-subscriptions-in-claude-code) | Anthropic（Claude Code Changelog）· 2026-12-15 | Claude Code 开启 MCP 事件订阅（Beta），允许编码 Agent 订阅构建或测试完成等外部事件再唤醒响应，把自动化工作流从盲目轮询推向事件驱动检查点。 | 已整理：[Claude Code 引入 MCP 事件订阅（Beta）：从轮询走向事件驱动｜中文导读](../posts/claude-code-mcp-events.html) | [AI 编程检查点与增量验证](2026-12-18-AI编程检查点与增量验证.md) |
| 2026-12-18 | 论文 | [Measuring the Impact of Early-2025 AI on Experienced Open-Source Developer Productivity](https://arxiv.org/abs/2507.09089)（[HTML 在线版](https://arxiv.org/html/2507.09089)） | Joel Becker 等（METR）· 2025-07 | 资深开源开发者 RCT 实证：体感提速 20%，实际计时却因上下文缺口、评审清理与返工慢了 19%，精准拆出拖慢 AI 开发工作流的真实因子。 | 已整理：[AI 工具真的让资深开发者更快了吗？METR 随机对照实验｜中文深度精读](../posts/metr-ai-dev-productivity.html) | [AI 编程检查点与增量验证](2026-12-18-AI编程检查点与增量验证.md) |
| 2026-12-18 | 跨领域 | [Personal Observations on the Reliability of the Shuttle (Appendix F)](https://www.nasa.gov/history/rogersrep/v2appf.htm) | Richard P. Feynman · NASA, June 1986 | 费曼在“挑战者号”调查附录中尖锐对比了“自上而下整机硬拼（SSME 发动机）”与“自下而上小步独立验证（Avionics 航电软件）”，直指工程检查点的本质。 | 已整理：[航天飞机可靠性个人观察（挑战者号事故调查报告附录 F）｜中文全译](../posts/feynman-shuttle-reliability.html) | [AI 编程检查点与增量验证](2026-12-18-AI编程检查点与增量验证.md) |
| 2026-12-08 | 新闻 | [AWS Ops Agent: The Next Evolution of AWS DevOps Agent](https://aws.amazon.com/blogs/mt/aws-ops-agent-evolution-of-aws-devops-agent/) | AWS Cloud Operations Blog · 2026-12-02 | AWS 将 DevOps Agent 升级为 Ops Agent，从被动查根因走向主动防错与标准化 runbook 执行，并把关键决策控制权留给人——可作为生产级开发/运维闭环设计的参照。 | 已整理：[AWS Ops Agent：从 DevOps Agent 迈向主动式智能运维｜中文详细导读](../posts/aws-ops-agent.html) | [软件分层转型与 Agent 闭环边界](2026-12-08-软件分层转型与Agent闭环边界.md) |
| 2026-12-08 | 论文 | [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657)（[HTML 在线版](https://arxiv.org/html/2503.13657)） | Mert Cemri 等（UC Berkeley）· 2025-10 v3 | 基于 7 个主流框架的 1,600+ 条执行轨迹归纳出 MAST 失败分类法（三类 14 种模式）：系统规格问题、Agent 间通信对齐失调、任务验证与终止失败。 | 已整理：[为什么多智能体（Multi-Agent）LLM 系统会失败？MAST 失败分类法｜中文深度精读](../posts/mast-multi-agent-failures.html) | [软件分层转型与 Agent 闭环边界](2026-12-08-软件分层转型与Agent闭环边界.md) |
| 2026-12-08 | 跨领域 | [Pace Layering: How Complex Systems Learn and Keep Learning](https://longnow.org/ideas/pace-layers/) | Stewart Brand · 2018（Long Now 开放版） | 建筑与复杂系统领域的步速分层原则（Fast learns, slow remembers）：快层试错创新、慢层稳定承重，解释软件底座与外围扩展失衡时的两种典型翻车路径。 | 已整理：[节奏分层：复杂系统如何学习并持续学习｜中文译稿](https://b43ij5x5bevci.ok.kimi.link) | [软件分层转型与 Agent 闭环边界](2026-12-08-软件分层转型与Agent闭环边界.md) |
| 2026-12-04 | 新闻 | [Move agentic AI into production with AWS Forward Deployed Engineering Competency Partners](https://aws.amazon.com/blogs/apn/aws-forward-deployed-engineering-competency/)（[AWS What's New 简讯](https://aws.amazon.com/about-aws/whats-new/2026/11/fde-competency-services-partners/)） | AWS APN Blog · 2026-11-29 | AWS 将 FDE（前线部署工程）做成官方能力认证，明确把交付底座复用（Demonstrated Harness Reuse）和客户可独立运维列为硬标准。 | 已整理：[AWS 前线部署工程（FDE）能力认证：将 Agentic AI 推向生产｜中文详细导读](../posts/aws-fde-competency.html) | [AI 能力卸载与判断力沉淀](2026-12-04-AI能力卸载与判断力沉淀.md) |
| 2026-12-04 | 论文 | [How AI Impacts Skill Formation](https://arxiv.org/abs/2601.20245)（[Anthropic 官方解读](https://www.anthropic.com/research/AI-assistance-coding-skills)） | Judy Hanwen Shen & Alex Tamkin · 2026-01 | 随机对照实验检验 AI 辅助对编程技能形成的影响：AI 组事后测验低 17%、调试退化最重，并拆出 6 种高/低认知参与的交互模式。 | 已整理：[AI 如何影响技能形成（Anthropic 随机对照实验）｜中文深度精读](../posts/ai-skill-formation.html) | [AI 能力卸载与判断力沉淀](2026-12-04-AI能力卸载与判断力沉淀.md) |
| 2026-12-04 | 跨领域 | [Shop Class as Soulcraft](https://www.thenewatlantis.com/publications/shop-class-as-soulcraft)（[原刊 PDF](https://www.thenewatlantis.com/wp-content/uploads/legacy-pdfs/TNA13-Crawford.pdf)） | Matthew B. Crawford · The New Atlantis, 2006 | 从摩托车维修与黑盒化工业设计出发，剖析失去动手排查的真实摩擦为何会削弱人的诊断直觉与掌控感。 | 已整理：[工艺课：一种灵魂技艺｜中文全译](https://2do4jvwrjejpo.ok.kimi.link) | [AI 能力卸载与判断力沉淀](2026-12-04-AI能力卸载与判断力沉淀.md) |

---

## 各期专题目录

- **2026-12-18**｜[AI 编程检查点与增量验证](2026-12-18-AI编程检查点与增量验证.md)
  - 关注问题：在 AI 编程工作流里，究竟把验证信号和人的检查点放在哪几个环节，才能既避免“全自动空转跑偏烧光成本”，又不退回成沉重的手工流程？
- **2026-12-08**｜[软件分层转型与 Agent 闭环边界](2026-12-08-软件分层转型与Agent闭环边界.md)
  - 关注问题：把一个已有软件改造成“底座 + CLI/知识库/Skill + 多 Agent 自动化闭环”时，哪些接口边界、协作规则与反馈设计决定它越跑越稳，而不是失控返工？
- **2026-12-04**｜[AI 能力卸载与判断力沉淀](2026-12-04-AI能力卸载与判断力沉淀.md)
  - 关注问题：把初级执行交给 AI 后，人会在什么条件下长出更高一层的判断与复用能力，又会在什么条件下悄悄失去排查问题和独立交付的根基？
