# 阅读推荐汇总（公开脱敏版）

围绕具体且可检验的技术与系统问题，按“新闻、论文、跨领域作品各一项”整理的轻量阅读推荐合集。每条外部入口均经实际访问核验，便于随时回看；这里不是待办清单，未读条目仅作备选。

---

## 全部推荐条目速查表（按期次倒序）

| 期次 | 类别 | 题名与入口 | 作者/机构·日期 | 一句话入选理由 | 所属专题 |
| --- | --- | --- | --- | --- | --- |
| 2026-12-08 | 新闻 | [AWS Ops Agent: The Next Evolution of AWS DevOps Agent](https://aws.amazon.com/blogs/mt/aws-ops-agent-evolution-of-aws-devops-agent/) | AWS Cloud Operations Blog · 2026-12-02 | 对照生产级 Agent 运维闭环：哪些动作适合标准化交给 Agent，哪些决策边界留给人 | [软件分层转型与 Agent 闭环边界](2026-12-08-软件分层转型与Agent闭环边界.md) |
| 2026-12-08 | 论文 | [Why Do Multi-Agent LLM Systems Fail?](https://arxiv.org/abs/2503.13657)（[HTML 版](https://arxiv.org/html/2503.13657)） | Mert Cemri 等（UC Berkeley）· 2025-10 v3 | 用 1,600+ 轨迹归纳多 Agent 失败的三类 14 种模式（规格、通信对齐、验收终止） | [软件分层转型与 Agent 闭环边界](2026-12-08-软件分层转型与Agent闭环边界.md) |
| 2026-12-08 | 跨领域 | [Pace Layering: How Complex Systems Learn and Keep Learning](https://longnow.org/ideas/pace-layers/) | Stewart Brand · 2018（Long Now 开放版） | 建筑与复杂系统“快层试错、慢层记事”框架，对照软件底座稳定与外围扩展快迭代的分层边界 | [软件分层转型与 Agent 闭环边界](2026-12-08-软件分层转型与Agent闭环边界.md) |
| 2026-12-04 | 新闻 | [Move agentic AI into production with AWS Forward Deployed Engineering Competency Partners](https://aws.amazon.com/blogs/apn/aws-forward-deployed-engineering-competency/)（[AWS What's New](https://aws.amazon.com/about-aws/whats-new/2026/11/fde-competency-services-partners/)） | AWS APN Blog · 2026-11-29 | 云厂商对 FDE（前线部署工程）的官方认证标准，重点突出交付底座复用与客户独立运维 | [AI 能力卸载与判断力沉淀](2026-12-04-AI能力卸载与判断力沉淀.md) |
| 2026-12-04 | 论文 | [How AI Impacts Skill Formation](https://arxiv.org/abs/2601.20245)（[Anthropic 解读](https://www.anthropic.com/research/AI-assistance-coding-skills)） | Judy Hanwen Shen & Alex Tamkin · 2026-01 | 随机对照实验检验 AI 辅助对技能形成的影响：调试能力退化最重，并拆出 6 种高/低认知参与模式 | [AI 能力卸载与判断力沉淀](2026-12-04-AI能力卸载与判断力沉淀.md) |
| 2026-12-04 | 跨领域 | [Shop Class as Soulcraft](https://www.thenewatlantis.com/publications/shop-class-as-soulcraft)（[原刊 PDF](https://www.thenewatlantis.com/wp-content/uploads/legacy-pdfs/TNA13-Crawford.pdf)） | Matthew B. Crawford · *The New Atlantis*, 2006 | 从机械维修与黑盒化工业设计出发，剖析失去动手排查摩擦为何会削弱人的诊断直觉 | [AI 能力卸载与判断力沉淀](2026-12-04-AI能力卸载与判断力沉淀.md) |

---

## 各期专题目录

- **2026-12-08**｜[软件分层转型与 Agent 闭环边界](2026-12-08-软件分层转型与Agent闭环边界.md)
  - 关注问题：把已有软件改造成“底座 + CLI/知识库/Skill + 多 Agent 自动化闭环”时，哪些接口边界、协作规则与反馈设计决定它越跑越稳，而不是失控返工？
- **2026-12-04**｜[AI 能力卸载与判断力沉淀](2026-12-04-AI能力卸载与判断力沉淀.md)
  - 关注问题：把初级执行交给 AI 后，人会在什么条件下长出更高一层的判断与复用能力，又会在什么条件下悄悄失去排查问题和独立交付的根基？
