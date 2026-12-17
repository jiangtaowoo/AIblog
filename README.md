# 个人博客

收录与 AI 对话生成的静态 HTML 文章，通过 GitHub Pages 发布：
https://jiangtaowoo.github.io/AIblog/

## 结构

- `articles.json` — 文章清单（真源）：每篇含 `title`、`url`、`date`（YYYY-MM-DD）、`summary`、`tags`，可选 `source`（生成所用 AI）、`pinned`（置顶）。
- `posts/` — 镜像到本站的文章 HTML 原文；`url` 指向 `posts/<文件名>.html`。抓不到原文时 `url` 保留外链。
- `build.py` — 由 `articles.json` 确定性生成 `index.html`（卡片列表、关键词搜索、标签筛选）。
- `index.html` — 生成产物，勿手改。

## 更新流程

1. 把新文章 URL 发给 Muse；
2. Muse 抓取标题/摘要/日期，尽量镜像原文到 `posts/`，在 `articles.json` 追加一条；
3. 运行 `python3 build.py` 重新生成首页；
4. 推送 `index.html`、`articles.json` 与新文章文件，验证上线。
