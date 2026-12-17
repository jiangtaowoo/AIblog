#!/usr/bin/env python3
"""由 articles.json 确定性生成博客首页 index.html。只用标准库。"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def esc(s):
    return html.escape(str(s or ""), quote=True)


def render(data):
    site = data.get("site", {})
    title = site.get("title", "个人博客")
    subtitle = site.get("subtitle", "")
    articles = sorted(
        data.get("articles", []),
        key=lambda a: (bool(a.get("pinned")), a.get("date", "")),
        reverse=True,
    )
    all_tags = []
    for a in articles:
        for t in a.get("tags", []):
            if t not in all_tags:
                all_tags.append(t)

    chips = ['<button class="chip active" data-tag="">全部</button>']
    for t in all_tags:
        chips.append(f'<button class="chip" data-tag="{esc(t)}">{esc(t)}</button>')

    cards = []
    for a in articles:
        tags = a.get("tags", [])
        search_text = " ".join(
            [a.get("title", ""), a.get("summary", ""), " ".join(tags), a.get("source", "")]
        ).lower()
        meta = [esc(a.get("date", ""))]
        if a.get("source"):
            meta.append(esc(a["source"]))
        if a.get("pinned"):
            meta.append("置顶")
        tag_html = "".join(f'<span class="tag">{esc(t)}</span>' for t in tags)
        cards.append(
            f'<article class="card" data-tags="{esc(" ".join(tags))}" '
            f'data-search="{esc(search_text)}">'
            f'<a class="card-link" href="{esc(a.get("url", "#"))}">'
            f'<h2>{esc(a.get("title", "未命名"))}</h2>'
            f'<p class="summary">{esc(a.get("summary", ""))}</p>'
            f'<p class="meta">{" · ".join(m for m in meta if m)}</p>'
            f'<p class="tags">{tag_html}</p>'
            f"</a></article>"
        )
    if not cards:
        cards.append('<p class="empty">暂无文章，敬请期待。</p>')

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(subtitle)}">
<style>
:root{{--bg:#fafafa;--surface:#fff;--text:#1a1a1a;--muted:#666;--border:#e5e5e5;--accent:#2563eb}}
@media(prefers-color-scheme:dark){{:root{{--bg:#111;--surface:#1c1c1e;--text:#f2f2f2;--muted:#a1a1aa;--border:#2e2e30;--accent:#60a5fa}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;line-height:1.6}}
main{{max-width:760px;margin:0 auto;padding:32px 16px 64px}}
h1{{font-size:28px;margin:0 0 4px}}
.subtitle{{color:var(--muted);margin:0 0 24px}}
#search{{width:100%;padding:10px 14px;font-size:16px;border:1px solid var(--border);border-radius:10px;background:var(--surface);color:var(--text)}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin:14px 0 20px}}
.chip{{padding:4px 14px;border:1px solid var(--border);border-radius:999px;background:var(--surface);color:var(--text);font-size:14px;cursor:pointer}}
.chip.active{{background:var(--accent);border-color:var(--accent);color:#fff}}
.card{{background:var(--surface);border:1px solid var(--border);border-radius:14px;margin-bottom:14px}}
.card-link{{display:block;padding:18px 20px;text-decoration:none;color:inherit}}
.card h2{{font-size:19px;margin:0 0 6px}}
.card:hover h2{{color:var(--accent)}}
.summary{{color:var(--muted);margin:0 0 10px;font-size:15px}}
.meta{{color:var(--muted);font-size:13px;margin:0}}
.tags{{margin:8px 0 0}}
.tag{{display:inline-block;font-size:12px;color:var(--accent);border:1px solid var(--border);border-radius:999px;padding:1px 10px;margin-right:6px}}
.empty,.noresult{{color:var(--muted);text-align:center;padding:48px 0}}
footer{{color:var(--muted);font-size:13px;text-align:center;margin-top:40px}}
</style>
</head>
<body>
<main>
<h1>{esc(title)}</h1>
<p class="subtitle">{esc(subtitle)}</p>
<input id="search" type="search" placeholder="搜索标题、摘要、标签…">
<div class="chips">{''.join(chips)}</div>
<section id="list">
{''.join(cards)}
<p class="noresult" id="noresult" hidden>没有匹配的文章。</p>
</section>
<footer>共 {len(articles)} 篇 · 由 Muse 维护更新</footer>
</main>
<script>
const search=document.getElementById('search'),cards=[...document.querySelectorAll('.card')],noresult=document.getElementById('noresult');
let activeTag='';
function apply(){{
  const q=search.value.trim().toLowerCase();let shown=0;
  for(const c of cards){{
    const ok=(!activeTag||c.dataset.tags.split(' ').includes(activeTag))&&(!q||c.dataset.search.includes(q));
    c.hidden=!ok;if(ok)shown++;
  }}
  noresult.hidden=shown>0;
}}
search.addEventListener('input',apply);
document.querySelectorAll('.chip').forEach(ch=>ch.addEventListener('click',()=>{{
  document.querySelectorAll('.chip').forEach(x=>x.classList.remove('active'));
  ch.classList.add('active');activeTag=ch.dataset.tag;apply();
}}));
</script>
</body>
</html>
"""


def main():
    data = json.loads((ROOT / "articles.json").read_text(encoding="utf-8"))
    out = ROOT / "index.html"
    out.write_text(render(data), encoding="utf-8")
    print(f"index.html 已生成：{len(data.get('articles', []))} 篇文章，{out.stat().st_size} 字节")


if __name__ == "__main__":
    main()
