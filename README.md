# 个人博客

收录与 AI 对话生成的静态 HTML 文章，通过 GitHub Pages 发布：
https://jiangtaowoo.github.io/AIblog/

## 结构

- `articles.json` — 文章清单（真源）：每篇含 `title`、`url`、`date`（YYYY-MM-DD）、`summary`、`tags`，可选 `source`（生成所用 AI）、`pinned`（置顶）。
- `content/` — 文章正文 Markdown 真源（`<slug>.md`）；他人著作全译只存导读版，全文不入库。
- `posts/` — 由 `build.py` 按博客风格生成的站内文章页；`articles.json` 里 `url` 指向 `posts/<slug>.html`，`original_url` 保留原页链接。
- `build.py` — 由 `articles.json` 确定性生成 `index.html`（卡片列表、关键词搜索、标签筛选）。
- `index.html` — 生成产物，勿手改。

## 更新流程

1. 把新文章 URL 发给 Muse；
2. Muse 抓取标题/摘要/日期与正文，正文转录为 `content/<slug>.md`（全译类只做导读），在 `articles.json` 追加一条；
3. 运行 `python3 build.py` 重新生成首页；
4. 推送 `index.html`、`articles.json`、`content/` 与 `posts/` 的新文件，验证上线。
