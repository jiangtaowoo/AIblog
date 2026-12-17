#!/usr/bin/env python3
"""由 articles.json 确定性生成博客首页 index.html。只用标准库。

设计：现代编辑风 —— 衬线大标题、渐变氛围光、毛玻璃粘性工具栏、
双列卡片网格（首篇特写）、标签按名称哈希着色、深浅色可切换。
"""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def esc(s):
    return html.escape(str(s or ""), quote=True)


def hue_of(text):
    return sum((i + 1) * ord(c) for i, c in enumerate(str(text))) % 360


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
    sources = sorted({a["source"] for a in articles if a.get("source")})

    chips = ['<button class="chip active" data-tag="">全部</button>']
    for t in all_tags:
        chips.append(
            f'<button class="chip" data-tag="{esc(t)}" style="--h:{hue_of(t)}">'
            f'<span class="dot"></span>{esc(t)}</button>'
        )

    cards = []
    for i, a in enumerate(articles):
        tags = a.get("tags", [])
        search_text = " ".join(
            [a.get("title", ""), a.get("summary", ""), " ".join(tags), a.get("source", "")]
        ).lower()
        meta = [esc(a.get("date", ""))]
        if a.get("source"):
            meta.append(esc(a["source"]))
        if a.get("pinned"):
            meta.append("置顶")
        tag_html = "".join(
            f'<span class="tag" style="--h:{hue_of(t)}">{esc(t)}</span>' for t in tags
        )
        featured = " featured" if i == 0 and len(articles) > 2 else ""
        badge = '<span class="badge">最新收录</span>' if featured else ""
        cards.append(
            f'<article class="card{featured}" data-tags="{esc("|".join(tags))}" '
            f'data-search="{esc(search_text)}" style="animation-delay:{min(i * 60, 480)}ms">'
            f'<a class="card-link" href="{esc(a.get("url", "#"))}">'
            f'<div class="card-top"><span class="num">{i + 1:02d}</span>{badge}'
            f'<span class="arrow" aria-hidden="true">↗</span></div>'
            f'<h2>{esc(a.get("title", "未命名"))}</h2>'
            f'<p class="summary">{esc(a.get("summary", ""))}</p>'
            f'<div class="card-foot"><p class="meta">{" · ".join(m for m in meta if m)}</p>'
            f'<p class="tags">{tag_html}</p></div>'
            f"</a></article>"
        )
    if not cards:
        cards.append('<p class="empty">暂无文章，敬请期待。</p>')

    stats = f"{len(articles)} 篇文章"
    if sources:
        stats += " · 来源 " + " / ".join(esc(s) for s in sources)
    stats += f" · {len(all_tags)} 个标签"

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(subtitle)}">
<script>try{{var t=localStorage.getItem('aiblog-theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<style>
:root{{--bg:#f6f4ef;--surface:rgba(255,255,255,.72);--surface-solid:#fff;--text:#171410;--muted:#6f6a5f;--border:rgba(23,20,16,.09);--accent:#6d28d9;--shadow:0 1px 2px rgba(23,20,16,.05),0 12px 32px -12px rgba(23,20,16,.14);--glow1:rgba(167,139,250,.5);--glow2:rgba(249,168,212,.45);--glow3:rgba(125,211,252,.4)}}
@media(prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#0d0c11;--surface:rgba(255,255,255,.045);--surface-solid:#17161d;--text:#f3f1ea;--muted:#a49e90;--border:rgba(255,255,255,.09);--accent:#a78bfa;--shadow:0 1px 2px rgba(0,0,0,.4),0 16px 40px -16px rgba(0,0,0,.6);--glow1:rgba(124,58,237,.42);--glow2:rgba(219,39,119,.3);--glow3:rgba(14,116,233,.3)}}}}
:root[data-theme="dark"]{{--bg:#0d0c11;--surface:rgba(255,255,255,.045);--surface-solid:#17161d;--text:#f3f1ea;--muted:#a49e90;--border:rgba(255,255,255,.09);--accent:#a78bfa;--shadow:0 1px 2px rgba(0,0,0,.4),0 16px 40px -16px rgba(0,0,0,.6);--glow1:rgba(124,58,237,.42);--glow2:rgba(219,39,119,.3);--glow3:rgba(14,116,233,.3)}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.65;-webkit-font-smoothing:antialiased;transition:background .35s,color .35s}}
.ambient{{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:0}}
.ambient::before{{content:"";position:absolute;inset:0;background-image:linear-gradient(var(--border) 1px,transparent 1px),linear-gradient(90deg,var(--border) 1px,transparent 1px);background-size:56px 56px;mask-image:radial-gradient(ellipse 90% 55% at 50% 0%,#000 30%,transparent 75%);opacity:.5}}
.orb{{position:absolute;border-radius:50%;filter:blur(70px)}}
.orb1{{width:520px;height:520px;background:var(--glow1);top:-260px;left:-120px}}
.orb2{{width:460px;height:460px;background:var(--glow2);top:-200px;right:-140px}}
.orb3{{width:380px;height:380px;background:var(--glow3);top:180px;left:42%}}
main{{position:relative;z-index:1;max-width:1020px;margin:0 auto;padding:0 20px 72px}}
header{{padding:72px 0 36px;position:relative}}
.eyebrow{{display:inline-flex;align-items:center;gap:8px;font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:var(--muted);border:1px solid var(--border);border-radius:999px;padding:5px 14px;background:var(--surface);backdrop-filter:blur(8px)}}
.eyebrow::before{{content:"";width:7px;height:7px;border-radius:50%;background:linear-gradient(135deg,#8b5cf6,#ec4899)}}
h1{{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:clamp(44px,8vw,76px);line-height:1.08;margin:22px 0 14px;font-weight:700;letter-spacing:.01em}}
h1 .grad{{background:linear-gradient(92deg,#7c3aed,#db2777 55%,#ea580c);-webkit-background-clip:text;background-clip:text;color:transparent}}
.subtitle{{font-size:clamp(16px,2.4vw,19px);color:var(--muted);margin:0 0 20px;max-width:560px}}
.stats{{font-size:13.5px;color:var(--muted);letter-spacing:.04em}}
#theme{{position:absolute;top:72px;right:0;width:42px;height:42px;border-radius:50%;border:1px solid var(--border);background:var(--surface);backdrop-filter:blur(8px);color:var(--text);cursor:pointer;display:grid;place-items:center;transition:transform .25s,border-color .25s}}
#theme:hover{{transform:rotate(20deg);border-color:var(--accent)}}
#theme svg{{width:19px;height:19px}}
.toolbar{{position:sticky;top:14px;z-index:10;background:var(--surface);backdrop-filter:blur(16px) saturate(1.4);-webkit-backdrop-filter:blur(16px) saturate(1.4);border:1px solid var(--border);border-radius:18px;padding:12px 14px;box-shadow:var(--shadow);margin-bottom:26px}}
.search-wrap{{display:flex;align-items:center;gap:10px}}
.search-wrap svg{{width:18px;height:18px;color:var(--muted);flex:none}}
#search{{flex:1;border:0;outline:0;background:transparent;color:var(--text);font-size:16px;padding:6px 0;min-width:0}}
#search::placeholder{{color:var(--muted)}}
#count{{font-size:12.5px;color:var(--muted);white-space:nowrap}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}}
.chip{{display:inline-flex;align-items:center;gap:7px;padding:5px 14px;border:1px solid var(--border);border-radius:999px;background:transparent;color:var(--text);font-size:13.5px;cursor:pointer;transition:all .2s}}
.chip .dot{{width:7px;height:7px;border-radius:50%;background:hsl(var(--h,260) 75% 58%)}}
.chip:hover{{border-color:hsl(var(--h,260) 75% 58%);transform:translateY(-1px)}}
.chip.active{{background:var(--text);color:var(--bg);border-color:var(--text)}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}}
.card{{background:var(--surface);backdrop-filter:blur(10px);border:1px solid var(--border);border-radius:22px;box-shadow:var(--shadow);overflow:hidden;position:relative;animation:rise .6s cubic-bezier(.22,.8,.3,1) both;transition:transform .3s cubic-bezier(.22,.8,.3,1),border-color .3s}}
.card::before{{content:"";position:absolute;inset:0 0 auto;height:3px;background:linear-gradient(90deg,#7c3aed,#db2777,#ea580c);opacity:0;transition:opacity .3s}}
.card:hover{{transform:translateY(-5px);border-color:rgba(139,92,246,.45)}}
.card:hover::before{{opacity:1}}
.card.featured{{grid-column:1/-1}}
@keyframes rise{{from{{opacity:0;transform:translateY(16px)}}to{{opacity:1;transform:none}}}}
.card-link{{display:flex;flex-direction:column;height:100%;padding:24px 26px 22px;text-decoration:none;color:inherit}}
.card-top{{display:flex;align-items:center;gap:12px;margin-bottom:14px}}
.num{{font-family:Georgia,serif;font-style:italic;font-size:15px;color:var(--muted)}}
.badge{{font-size:11.5px;letter-spacing:.14em;color:#fff;background:linear-gradient(92deg,#7c3aed,#db2777);border-radius:999px;padding:3px 11px}}
.arrow{{margin-left:auto;font-size:19px;color:var(--muted);transition:all .25s}}
.card:hover .arrow{{color:var(--accent);transform:translate(3px,-3px)}}
.card h2{{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:21px;line-height:1.4;margin:0 0 10px;font-weight:700}}
.card.featured h2{{font-size:clamp(26px,4vw,34px)}}
.summary{{color:var(--muted);font-size:15px;margin:0 0 18px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}
.card.featured .summary{{-webkit-line-clamp:2;font-size:16px;max-width:720px}}
.card-foot{{margin-top:auto}}
.meta{{color:var(--muted);font-size:12.5px;letter-spacing:.05em;margin:0 0 10px}}
.tags{{margin:0;display:flex;flex-wrap:wrap;gap:6px}}
.tag{{font-size:12px;padding:2px 11px;border-radius:999px;color:hsl(var(--h) 65% 42%);background:hsl(var(--h) 80% 55%/.13);border:1px solid hsl(var(--h) 70% 55%/.25)}}
@media(prefers-color-scheme:dark){{:root:not([data-theme="light"]) .tag{{color:hsl(var(--h) 85% 78%)}}}}
:root[data-theme="dark"] .tag{{color:hsl(var(--h) 85% 78%)}}
.empty,.noresult{{color:var(--muted);text-align:center;padding:64px 0;grid-column:1/-1}}
footer{{margin-top:52px;padding-top:24px;border-top:1px solid var(--border);color:var(--muted);font-size:13px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}}
@media(max-width:680px){{.grid{{grid-template-columns:1fr}}header{{padding-top:48px}}#theme{{top:48px}}.card-link{{padding:20px}}}}
@media(prefers-reduced-motion:reduce){{.card{{animation:none}}html{{scroll-behavior:auto}}}}
</style>
</head>
<body>
<div class="ambient" aria-hidden="true"><div class="orb orb1"></div><div class="orb orb2"></div><div class="orb orb3"></div></div>
<main>
<header>
<span class="eyebrow">AI-Generated Essays</span>
<button id="theme" aria-label="切换深浅色" title="切换深浅色"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
<h1>{esc(title)}<span class="grad">.</span></h1>
<p class="subtitle">{esc(subtitle)}——每一次与 AI 的对话，都可能留下一篇文章。</p>
<p class="stats">{stats}</p>
</header>
<div class="toolbar">
<div class="search-wrap">
<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
<input id="search" type="search" placeholder="搜索标题、摘要、标签…">
<span id="count"></span>
</div>
<div class="chips">{''.join(chips)}</div>
</div>
<section class="grid" id="list">
{''.join(cards)}
<p class="noresult" id="noresult" hidden>没有匹配的文章，换个关键词试试。</p>
</section>
<footer><span>{esc(title)} · 与 AI 对话生成的文章集</span><span>由 Muse 维护更新</span></footer>
</main>
<script>
const search=document.getElementById('search'),cards=[...document.querySelectorAll('.card')],
noresult=document.getElementById('noresult'),count=document.getElementById('count');
let activeTag='';
function apply(){{
  const q=search.value.trim().toLowerCase();let shown=0;
  for(const c of cards){{
    const ok=(!activeTag||c.dataset.tags.split('|').includes(activeTag))&&(!q||c.dataset.search.includes(q));
    c.hidden=!ok;if(ok)shown++;
  }}
  noresult.hidden=shown>0;
  count.textContent=shown===cards.length?('共 '+cards.length+' 篇'):('显示 '+shown+' / '+cards.length+' 篇');
}}
search.addEventListener('input',apply);
document.querySelectorAll('.chip').forEach(ch=>ch.addEventListener('click',()=>{{
  document.querySelectorAll('.chip').forEach(x=>x.classList.remove('active'));
  ch.classList.add('active');activeTag=ch.dataset.tag;apply();
}}));
apply();
document.getElementById('theme').addEventListener('click',()=>{{
  const root=document.documentElement;
  const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme=dark?'light':'dark';
  try{{localStorage.setItem('aiblog-theme',root.dataset.theme)}}catch(e){{}}
}});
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
