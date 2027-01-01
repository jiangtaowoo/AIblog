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
        ext = (
            ' target="_blank" rel="noopener"'
            if str(a.get("url", "")).startswith("http")
            else ""
        )
        cards.append(
            f'<article class="card{featured}" data-tags="{esc("|".join(tags))}" '
            f'data-search="{esc(search_text)}" style="animation-delay:{min(i * 60, 480)}ms">'
            f'<a class="card-link" href="{esc(a.get("url", "#"))}"{ext}>'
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
:root{{--bg:#f6f4ef;--surface:rgba(255,255,255,.72);--surface-solid:#fff;--text:#171410;--muted:#6f6a5f;--border:rgba(23,20,16,.09);--accent:#6d28d9;--shadow:0 1px 2px rgba(23,20,16,.05),0 12px 32px -12px rgba(23,20,16,.14);--glow1:rgba(167,139,250,.16);--glow2:rgba(249,168,212,.13);--glow3:rgba(125,211,252,.12)}}
@media(prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#0d0c11;--surface:rgba(255,255,255,.045);--surface-solid:#17161d;--text:#f3f1ea;--muted:#a49e90;--border:rgba(255,255,255,.09);--accent:#a78bfa;--shadow:0 1px 2px rgba(0,0,0,.4),0 16px 40px -16px rgba(0,0,0,.6);--glow1:rgba(124,58,237,.16);--glow2:rgba(219,39,119,.11);--glow3:rgba(14,116,233,.11)}}}}
:root[data-theme="dark"]{{--bg:#0d0c11;--surface:rgba(255,255,255,.045);--surface-solid:#17161d;--text:#f3f1ea;--muted:#a49e90;--border:rgba(255,255,255,.09);--accent:#a78bfa;--shadow:0 1px 2px rgba(0,0,0,.4),0 16px 40px -16px rgba(0,0,0,.6);--glow1:rgba(124,58,237,.16);--glow2:rgba(219,39,119,.11);--glow3:rgba(14,116,233,.11)}}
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
.eyebrow::before{{content:"";width:7px;height:7px;border-radius:50%;background:var(--accent)}}
h1{{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:clamp(44px,8vw,76px);line-height:1.08;margin:22px 0 14px;font-weight:700;letter-spacing:.01em}}
h1 .grad{{color:var(--accent)}}
.subtitle{{font-size:clamp(16px,2.4vw,19px);color:var(--muted);margin:0 0 20px}}
.stats{{font-size:13.5px;color:var(--muted);letter-spacing:.04em}}
#theme{{position:absolute;top:72px;right:0;width:42px;height:42px;border-radius:50%;border:1px solid var(--border);background:var(--surface);backdrop-filter:blur(8px);color:var(--text);cursor:pointer;display:grid;place-items:center;transition:transform .25s,border-color .25s}}
#theme:hover{{transform:rotate(20deg);border-color:var(--accent)}}
#theme svg{{width:19px;height:19px}}
.toolbar{{position:static;background:var(--surface);backdrop-filter:blur(16px) saturate(1.4);-webkit-backdrop-filter:blur(16px) saturate(1.4);border:1px solid var(--border);border-radius:18px;padding:12px 14px;box-shadow:var(--shadow);margin-bottom:26px}}
.search-wrap{{display:flex;align-items:center;gap:10px}}
.search-wrap svg{{width:18px;height:18px;color:var(--muted);flex:none}}
#search{{flex:1;border:0;outline:0;background:transparent;color:var(--text);font-size:16px;padding:6px 0;min-width:0}}
#search::placeholder{{color:var(--muted)}}
#count{{font-size:12.5px;color:var(--muted);white-space:nowrap}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}}
.chip{{display:inline-flex;align-items:center;gap:7px;padding:5px 14px;border:1px solid var(--border);border-radius:999px;background:transparent;color:var(--text);font-size:13.5px;cursor:pointer;transition:all .2s}}
.chip .dot{{width:7px;height:7px;border-radius:50%;background:hsl(var(--h,260) 45% 55%)}}
.chip:hover{{border-color:hsl(var(--h,260) 45% 55%);transform:translateY(-1px)}}
.chip.active{{background:var(--text);color:var(--bg);border-color:var(--text)}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}}
.card{{background:var(--surface);backdrop-filter:blur(10px);border:1px solid var(--border);border-radius:22px;box-shadow:var(--shadow);overflow:hidden;position:relative;animation:rise .6s cubic-bezier(.22,.8,.3,1) both;transition:transform .3s cubic-bezier(.22,.8,.3,1),border-color .3s}}
.card::before{{content:"";position:absolute;inset:0 0 auto;height:2px;background:var(--accent);opacity:0;transition:opacity .3s}}
.card:hover{{transform:translateY(-4px);border-color:rgba(109,40,217,.35)}}
.card:hover::before{{opacity:1}}
.card.featured{{grid-column:1/-1}}
@keyframes rise{{from{{opacity:0;transform:translateY(16px)}}to{{opacity:1;transform:none}}}}
.card-link{{display:flex;flex-direction:column;height:100%;padding:24px 26px 22px;text-decoration:none;color:inherit}}
.card-top{{display:flex;align-items:center;gap:12px;margin-bottom:14px}}
.num{{font-family:Georgia,serif;font-style:italic;font-size:15px;color:var(--muted)}}
.badge{{font-size:11.5px;letter-spacing:.14em;color:var(--bg);background:var(--text);border-radius:999px;padding:3px 11px}}
.arrow{{margin-left:auto;font-size:19px;color:var(--muted);transition:all .25s}}
.card:hover .arrow{{color:var(--accent);transform:translate(3px,-3px)}}
.card h2{{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:21px;line-height:1.4;margin:0 0 10px;font-weight:700}}
.card.featured h2{{font-size:clamp(26px,4vw,34px)}}
.summary{{color:var(--muted);font-size:15px;margin:0 0 18px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}}
.card.featured .summary{{-webkit-line-clamp:2;font-size:16px;max-width:720px}}
.card-foot{{margin-top:auto}}
.meta{{color:var(--muted);font-size:12.5px;letter-spacing:.05em;margin:0 0 10px}}
.tags{{margin:0;display:flex;flex-wrap:wrap;gap:6px}}
.tag{{font-size:12px;padding:2px 11px;border-radius:999px;color:hsl(var(--h) 38% 38%);background:hsl(var(--h) 45% 55%/.10);border:1px solid hsl(var(--h) 40% 55%/.20)}}
@media(prefers-color-scheme:dark){{:root:not([data-theme="light"]) .tag{{color:hsl(var(--h) 55% 76%)}}}}
:root[data-theme="dark"] .tag{{color:hsl(var(--h) 55% 76%)}}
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
<a class="eyebrow" href="recommendations/" style="text-decoration:none;margin-left:8px;color:var(--accent)">阅读推荐 →</a>
<button id="theme" aria-label="切换深浅色" title="切换深浅色"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
<h1>{esc(title)}<span class="grad">.</span></h1>
<p class="subtitle">{esc(subtitle)}——每一次与 AI 的对话，都可能留下一篇文章。</p>
<p class="stats">{stats}</p>
</header>
<div class="toolbar">
<div class="search-wrap">
<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
<input id="search" type="search" placeholder="搜索标题、摘要、标签…（按 / 搜索，ESC 退出）">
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
document.addEventListener('keydown',e=>{{
  if(e.key==='/'&&!e.ctrlKey&&!e.metaKey&&!e.altKey&&!e.isComposing){{
    const el=document.activeElement;
    if(!el||(!['INPUT','TEXTAREA','SELECT'].includes(el.tagName)&&!el.isContentEditable)){{
      e.preventDefault();search.focus();search.select();
    }}
  }}else if(e.key==='Escape'){{
    if(document.activeElement===search||search.value){{
      e.preventDefault();
      if(search.value){{search.value='';apply();}}
      search.blur();
    }}
  }}
}});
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
    built = build_posts(data)
    if built:
        print("文章页已生成：" + ", ".join(built))



# ---------- 文章页：content/<slug>.md -> posts/<slug>.html ----------
import re


def _inline(text):
    text = esc(text)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", text)
    text = re.sub(
        r"\[([^\]]+)\]\((https?://[^)\s]+)\)",
        r'<a href="\2" target="_blank" rel="noopener">\1</a>',
        text,
    )
    return text


def md_to_html(md):
    """极简 Markdown 转 HTML：标题/段落/列表/引用/表格/代码块/分隔线。返回 (html, toc)。"""
    lines = md.splitlines()
    # 去掉 YAML 头
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                lines = lines[i + 1:]
                break
    out, toc = [], []
    i, n = 0, len(lines)
    sec = 0
    while i < n:
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        dm = re.match(r"^:::(layers|cards|flow|callout|nest|rows)\s*(.*)$", stripped)
        if dm:
            kind, arg = dm.group(1), dm.group(2).strip()
            i += 1
            buf = []
            while i < n and lines[i].strip() != ":::":
                if lines[i].strip():
                    buf.append(lines[i].strip())
                i += 1
            i += 1  # 跳过结束 :::
            if kind == "callout":
                label = f'<span class="callout-label">{esc(arg)}</span>' if arg else ""
                inner = "".join(f"<p>{_inline(b)}</p>" for b in buf)
                out.append(f'<aside class="callout">{label}{inner}</aside>')
            else:
                items = []
                for b in buf:
                    parts = [x.strip() for x in b.split("|")]
                    if len(parts) >= 3:
                        items.append((parts[0], parts[1], "|".join(parts[2:])))
                    elif len(parts) == 2:
                        items.append(("", parts[0], parts[1]))
                    else:
                        items.append(("", parts[0], ""))
                if kind == "layers":
                    rows = []
                    for idx, (title, label, desc) in enumerate(items):
                        if idx:
                            rows.append('<div class="layer-arrow" aria-hidden="true"><svg viewBox="0 0 24 36" width="18" height="27"><path d="M12 2v28M5 23l7 8 7-8" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></div>')
                        rows.append(
                            '<div class="layer">'
                            f'<strong class="comp-title">{_inline(title)}</strong>'
                            f'<p>{_inline(desc)}</p></div>'
                        )
                    out.append('<div class="layers">' + "".join(rows) + "</div>")
                elif kind == "nest":
                    # items 自外而内：逐层包裹，内层在最里面
                    inner = ""
                    for title, label, desc in reversed(items):
                        core = " nest-core" if not inner else ""
                        inner = (
                            f'<div class="nest-level{core}">'
                            '<div class="nest-head">'
                            f'<span class="comp-label">{esc(label)}</span>'
                            f'<strong class="comp-title">{_inline(title)}</strong>'
                            f'<p>{_inline(desc)}</p></div>'
                            + inner
                            + "</div>"
                        )
                    out.append('<div class="nest">' + inner + "</div>")
                elif kind == "rows":
                    rows = []
                    for title, label, desc in items:
                        rows.append(
                            '<div class="panel-row">'
                            f'<span class="comp-label">{esc(label)}</span>'
                            f'<strong class="panel-title">{_inline(title)}</strong>'
                            f'<p>{_inline(desc)}</p></div>'
                        )
                    out.append('<div class="panel">' + "".join(rows) + "</div>")
                else:
                    rows = []
                    for title, label, desc in items:
                        rows.append(
                            '<div class="comp-card">'
                            f'<span class="comp-label">{esc(label)}</span>'
                            f'<strong class="comp-title">{_inline(title)}</strong>'
                            f'<p>{_inline(desc)}</p></div>'
                        )
                    out.append(f'<div class="{kind}">' + "".join(rows) + "</div>")
            continue
        if stripped.startswith("```"):
            buf = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append(
                '<div class="codeblock"><div class="code-head"><span>CODE</span>'
                '<button class="copy" type="button">复制</button></div>'
                "<pre><code>" + esc("\n".join(buf)) + "</code></pre></div>"
            )
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            if level == 1:
                i += 1
                continue  # 文章大标题由模板渲染
            if level == 2:
                sec += 1
                anchor = f"sec-{sec}"
                toc.append((anchor, text))
                out.append(f'<h2 id="{anchor}">{_inline(text)}</h2>')
            else:
                out.append(f"<h{level}>{_inline(text)}</h{level}>")
            i += 1
            continue
        if re.match(r"^(-{3,}|\*{3,})$", stripped):
            out.append("<hr>")
            i += 1
            continue
        if stripped.startswith("|") and i + 1 < n and re.match(
            r"^\|[\s:|-]+\|$", lines[i + 1].strip()
        ):
            def cells(row):
                return [c.strip() for c in row.strip().strip("|").split("|")]
            head = cells(stripped)
            i += 2
            rows = []
            while i < n and lines[i].strip().startswith("|"):
                rows.append(cells(lines[i]))
                i += 1
            th = "".join(f"<th>{_inline(c)}</th>" for c in head)
            trs = "".join(
                "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>"
                for r in rows
            )
            out.append(
                f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead>'
                f"<tbody>{trs}</tbody></table></div>"
            )
            continue
        if stripped.startswith(">"):
            buf = []
            while i < n and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip().lstrip(">").strip())
                i += 1
            inner = "".join(f"<p>{_inline(b)}</p>" for b in buf if b)
            out.append(f"<blockquote>{inner}</blockquote>")
            continue
        if re.match(r"^[-*]\s+", stripped):
            items = []
            while i < n and re.match(r"^[-*]\s+", lines[i].strip()):
                items.append(re.sub(r"^[-*]\s+", "", lines[i].strip()))
                i += 1
            lead = all(x.startswith("**") for x in items) and len(items) >= 2
            cls = ' class="lead-list"' if lead else ""
            out.append(f"<ul{cls}>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + "</ul>")
            continue
        if re.match(r"^\d+[.、)]\s+", stripped):
            items = []
            while i < n and re.match(r"^\d+[.、)]\s+", lines[i].strip()):
                items.append(re.sub(r"^\d+[.、)]\s+", "", lines[i].strip()))
                i += 1
            out.append("<ol>" + "".join(f"<li>{_inline(x)}</li>" for x in items) + "</ol>")
            continue
        if stripped.startswith("[图：") or stripped.startswith("[图:"):
            out.append(f'<figure class="fig-note">{esc(stripped.strip("[]"))}</figure>')
            i += 1
            continue
        buf = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if not nxt or re.match(r"^(#{1,4}\s|>|[-*]\s|\d+[.、)]\s|\||```)", nxt):
                break
            buf.append(nxt)
            i += 1
        out.append(f"<p>{_inline(''.join(buf))}</p>")
    return "\n".join(out), toc


POST_CSS = """
:root{--bg:#f6f4ef;--surface:rgba(255,255,255,.78);--text:#211c14;--muted:#756e60;--border:rgba(33,28,20,.11);--accent:#6d28d9;--code-bg:#211c14;--code-text:#f3efe4;--callout:rgba(109,40,217,.055);--glow1:rgba(167,139,250,.14);--glow2:rgba(249,168,212,.11)}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#121116;--surface:rgba(255,255,255,.05);--text:#ece8dd;--muted:#a79f8f;--border:rgba(255,255,255,.11);--accent:#b79cff;--code-bg:#08080a;--callout:rgba(167,139,250,.08);--glow1:rgba(124,58,237,.14);--glow2:rgba(219,39,119,.09)}}
:root[data-theme="dark"]{--bg:#121116;--surface:rgba(255,255,255,.05);--text:#ece8dd;--muted:#a79f8f;--border:rgba(255,255,255,.11);--accent:#b79cff;--code-bg:#08080a;--callout:rgba(167,139,250,.08);--glow1:rgba(124,58,237,.14);--glow2:rgba(219,39,119,.09)}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;font-weight:400;-webkit-font-smoothing:antialiased;transition:background .35s,color .35s}
.ambient{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:0}
.orb{position:absolute;border-radius:50%;filter:blur(80px)}
.orb1{width:520px;height:520px;background:var(--glow1);top:-300px;left:-160px}
.orb2{width:440px;height:440px;background:var(--glow2);top:-240px;right:-180px}
#progress{position:fixed;top:0;left:0;height:2px;width:0;background:var(--accent);z-index:60}
.topbar{position:sticky;top:0;z-index:50;background:var(--surface);backdrop-filter:blur(14px) saturate(1.3);-webkit-backdrop-filter:blur(14px) saturate(1.3);border-bottom:1px solid var(--border)}
.topbar-in{max-width:820px;margin:0 auto;padding:0 20px;height:54px;display:flex;align-items:center;gap:14px}
.back{color:var(--muted);text-decoration:none;font-size:14px;white-space:nowrap}
.back:hover{color:var(--accent)}
.top-title{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px;color:var(--muted)}
.top-btn{border:1px solid var(--border);background:transparent;color:var(--text);border-radius:999px;padding:6px 16px;font-size:13.5px;cursor:pointer;white-space:nowrap}
.top-btn:hover{border-color:var(--accent);color:var(--accent)}
a.top-btn{text-decoration:none;display:inline-block}
#theme{width:36px;height:36px;padding:0;border-radius:50%;display:grid;place-items:center;flex:none}
#theme svg{width:17px;height:17px}
#toc-panel{display:none;border-top:1px dotted var(--border)}
#toc-panel.open{display:block}
#toc-panel ol{max-width:820px;margin:0 auto;padding:16px 20px 20px;list-style:none;display:grid;grid-template-columns:1fr 1fr;gap:4px 36px;counter-reset:toc}
#toc-panel li{counter-increment:toc;border-bottom:1px dotted var(--border);padding:7px 0}
#toc-panel a{color:var(--text);text-decoration:none;font-size:14.5px}
#toc-panel a::before{content:counter(toc,decimal-leading-zero);color:var(--accent);font-family:Georgia,serif;font-style:italic;margin-right:10px;font-size:13px}
#toc-panel a:hover{color:var(--accent)}
main{position:relative;z-index:1;max-width:760px;margin:0 auto;padding:64px 20px 80px}
.eyebrow{display:flex;align-items:center;gap:12px;font-size:12px;letter-spacing:.24em;text-transform:uppercase;color:var(--muted)}
.eyebrow::before{content:"";width:28px;height:2px;background:var(--accent)}
h1{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:clamp(32px,5.6vw,46px);line-height:1.28;margin:20px 0 18px;font-weight:700}
.lede{font-size:19px;line-height:1.75;color:var(--muted);margin:0 0 28px}
.meta-row{display:flex;flex-wrap:wrap;gap:10px 34px;border-top:1px solid var(--border);border-bottom:1px solid var(--border);padding:14px 0;margin:0 0 18px;font-size:13.5px}
.meta-row span{color:var(--muted);letter-spacing:.08em;margin-right:10px}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:0}
.tag{font-size:12px;padding:2px 11px;border-radius:999px;color:hsl(var(--h) 38% 38%);background:hsl(var(--h) 45% 55%/.10);border:1px solid hsl(var(--h) 40% 55%/.20)}
@media(prefers-color-scheme:dark){:root:not([data-theme="light"]) .tag{color:hsl(var(--h) 55% 76%)}}
:root[data-theme="dark"] .tag{color:hsl(var(--h) 55% 76%)}
article{font-size:17.5px;line-height:1.9;margin-top:44px;counter-reset:sec}
article p{margin:0 0 1.35em}
article h2{counter-increment:sec;font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:27px;line-height:1.4;margin:2.6em 0 .9em;padding-top:1.1em;border-top:1px solid var(--border);scroll-margin-top:76px}
article h2::before{content:counter(sec,decimal-leading-zero);display:block;font-family:Georgia,serif;font-style:italic;font-size:14px;color:var(--accent);letter-spacing:.18em;margin-bottom:10px}
article h3{font-size:19px;margin:2em 0 .7em}
article h4{font-size:17px;margin:1.7em 0 .6em}
article ul,article ol{margin:0 0 1.4em;padding-left:1.4em}
article li{margin:.55em 0}
article ul{list-style:none;padding-left:.2em}
article ul li{position:relative;padding-left:1.3em}
article ul li::before{content:"";position:absolute;left:.15em;top:.72em;width:6px;height:6px;border-radius:50%;background:var(--accent);opacity:.65}
article blockquote{margin:1.8em 0;padding:6px 0 6px 22px;border-left:2px solid var(--accent);font-family:"Songti SC","STSong",Georgia,serif;font-size:18px}
article blockquote p{margin:0 0 .8em}
article code{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.86em;background:var(--surface);border:1px solid var(--border);border-radius:999px;padding:1px 8px}
.codeblock{background:var(--code-bg);color:var(--code-text);border-radius:14px;margin:0 0 1.5em;overflow:hidden}
.codeblock .code-head{display:flex;justify-content:space-between;align-items:center;padding:10px 16px;border-bottom:1px dotted rgba(255,255,255,.25);font-size:12.5px;letter-spacing:.1em;color:rgba(243,239,228,.65)}
.codeblock .copy{border:1px solid rgba(255,255,255,.3);background:transparent;color:var(--code-text);border-radius:999px;padding:3px 14px;font-size:12.5px;cursor:pointer}
.codeblock pre{margin:0;padding:16px 20px;overflow-x:auto}
.codeblock code{background:none;border:0;padding:0;color:inherit;font-size:14px;line-height:1.75;border-radius:0}
article a{color:var(--accent);text-decoration:none;border-bottom:1px solid currentColor}
article hr{border:0;border-top:1px solid var(--border);margin:2.6em auto;width:56px}
.table-wrap{overflow-x:auto;margin:0 0 1.5em}
article table{border-collapse:collapse;width:100%;font-size:14.5px;line-height:1.65}
article th,article td{padding:12px 14px 12px 0;text-align:left;border-bottom:1px dotted var(--border);vertical-align:top}
article thead th{font-weight:700;border-bottom:1px solid var(--border);white-space:nowrap}
.fig-note{margin:1.8em 0;padding:22px;border:1px dashed var(--border);border-radius:14px;color:var(--muted);font-size:14px;text-align:center}
.callout{background:var(--callout);border:1px solid var(--border);border-radius:14px;padding:18px 22px;margin:0 0 1.5em;font-size:16px}
#to-top{position:fixed;right:22px;bottom:26px;width:44px;height:44px;border-radius:50%;border:1px solid var(--border);background:var(--surface);backdrop-filter:blur(10px);color:var(--text);cursor:pointer;font-size:18px;opacity:0;pointer-events:none;transition:opacity .3s;z-index:50}
#to-top.show{opacity:1;pointer-events:auto}
footer{margin-top:72px;padding-top:24px;border-top:1px solid var(--border);color:var(--muted);font-size:13px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}
footer a{color:var(--muted)}

.layers{margin:2.4em 0}
.layer{border-top:1px solid var(--border);border-bottom:1px solid var(--border);padding:26px 16px;text-align:center}
.layer p{margin:8px 0 0;color:var(--muted);font-size:15.5px;line-height:1.7}
.layer-arrow{display:flex;justify-content:center;padding:14px 0;color:var(--accent)}
.comp-label{display:block;font-size:11.5px;letter-spacing:.26em;text-transform:uppercase;color:var(--accent);margin-bottom:6px}
.comp-title{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:22px;font-weight:700}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:0 40px;margin:2em 0}
.comp-card{border-top:1px solid var(--border);padding:20px 2px 22px}
.comp-card p{margin:8px 0 0;color:var(--muted);font-size:15.5px;line-height:1.75}
.flow{display:flex;flex-direction:column;margin:2em 0}
.flow .comp-card{position:relative;border-top:0;border-bottom:1px dotted var(--border);padding:18px 2px 20px}
.flow .comp-card:first-child{border-top:1px solid var(--border)}
.flow .comp-card:not(:last-child){margin-bottom:30px}
.flow .comp-card:not(:last-child)::after{content:"↓";position:absolute;left:50%;bottom:-27px;transform:translateX(-50%);color:var(--accent);font-size:17px}
.callout{background:transparent;border:1px dashed var(--border);border-radius:4px}
.callout-label{display:block;font-size:12.5px;letter-spacing:.14em;color:var(--accent);margin-bottom:8px;font-weight:700}
.callout p{margin:0 0 .7em}
.callout p:last-child{margin-bottom:0}
article ul.lead-list{padding-left:0}
article ul.lead-list li{padding:14px 2px;border-bottom:1px dotted var(--border);margin:0}
article ul.lead-list li:first-child{border-top:1px solid var(--border)}
article ul.lead-list li::before{display:none}
article ol{list-style:none;padding-left:0;counter-reset:step}
article ol li{counter-increment:step;position:relative;padding:16px 0 16px 52px;margin:0;border-bottom:1px solid var(--border)}
article ol li:first-child{border-top:1px solid var(--border)}
article ol li::before{content:counter(step);position:absolute;left:2px;top:12px;font-family:Georgia,serif;font-size:26px;color:var(--accent)}
@media(max-width:680px){.cards{grid-template-columns:1fr}.layer{padding:22px 8px}}

.nest{margin:2.4em 0}
.nest-level{border:1px solid var(--border);border-radius:2px;padding:24px 28px 20px;background:var(--surface)}
.nest-level .nest-level{margin:20px 9% 4px;background:transparent}
.nest-head p{margin:6px 0 0;color:var(--muted);font-size:15.5px;line-height:1.7}
.nest-core{background:var(--bg)}
@media(max-width:680px){.nest-level{padding:18px 14px 14px}.nest-level .nest-level{margin-inline:4%}}

.panel{border:1px solid var(--border);border-radius:2px;background:var(--surface);margin:2em 0;padding:6px 24px}
.panel-row{padding:16px 0;border-bottom:1px dotted var(--border)}
.panel-row:last-child{border-bottom:0}
.panel-title{font-size:17px;font-weight:700}
.panel-row p{margin:5px 0 0;color:var(--muted);font-size:15.5px;line-height:1.7}
.panel-row .comp-label{margin-bottom:3px}
@media(max-width:680px){main{padding-top:44px}#toc-panel ol{grid-template-columns:1fr}article{font-size:17px}.top-title{display:none}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""


def _short_title(text, limit=22):
    text = re.sub(r"^[0-9０-９]+[.、)）\s]*", "", text).strip()
    return text if len(text) <= limit else text[:limit] + "…"


def render_post(article, md_text):
    body, toc = md_to_html(md_text)
    tags = article.get("tags", [])
    tag_html = "".join(
        f'<span class="tag" style="--h:{hue_of(t)}">{esc(t)}</span>' for t in tags
    )
    toc_html = ""
    toc_btn = ""
    if len(toc) >= 3:
        items = "".join(
            f'<li><a href="#{anchor}">{esc(_short_title(text))}</a></li>'
            for anchor, text in toc
        )
        toc_html = f'<nav id="toc-panel"><ol>{items}</ol></nav>'
        toc_btn = '<button class="top-btn" id="toc-btn">目录</button>'
    original = article.get("original_url", "")
    original_html = (
        f'<a href="{esc(original)}" target="_blank" rel="noopener">查看 Kimi 原页 ↗</a>'
        if original
        else ""
    )
    original_btn = (
        f'<a class="top-btn" href="{esc(original)}" target="_blank" rel="noopener">Kimi 原文 ↗</a>'
        if original
        else ""
    )
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(article.get('title', ''))} · 个人博客</title>
<meta name="description" content="{esc(article.get('summary', ''))}">
<script>try{{var t=localStorage.getItem('aiblog-theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<style>{POST_CSS}</style>
</head>
<body>
<div class="ambient" aria-hidden="true"><div class="orb orb1"></div><div class="orb orb2"></div></div>
<div id="progress"></div>
<div class="topbar"><div class="topbar-in">
<a class="back" href="../index.html">← 个人博客</a>
<span class="top-title">{esc(article.get('title', ''))}</span>
{original_btn}
{toc_btn}
<button class="top-btn" id="theme" aria-label="切换深浅色" title="切换深浅色"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
</div>{toc_html}</div>
<main>
<header>
<span class="eyebrow">{esc(article.get('source', 'AI'))} · Article</span>
<h1>{esc(article.get('title', ''))}</h1>
<p class="lede">{esc(article.get('summary', ''))}</p>
<div class="meta-row"><div><span>收录</span>{esc(article.get('date', ''))}</div><div><span>来源</span>{esc(article.get('source', ''))}</div></div>
<p class="tags">{tag_html}</p>
</header>
<article>
{body}
</article>
<footer><span>个人博客 · 与 AI 对话生成的文章</span>{original_html}</footer>
</main>
<button id="to-top" aria-label="回到顶部">↑</button>
<script>
const root=document.documentElement;
document.getElementById('theme').addEventListener('click',()=>{{
  const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme=dark?'light':'dark';
  try{{localStorage.setItem('aiblog-theme',root.dataset.theme)}}catch(e){{}}
}});
const tocBtn=document.getElementById('toc-btn'),tocPanel=document.getElementById('toc-panel');
if(tocBtn)tocBtn.addEventListener('click',()=>tocPanel.classList.toggle('open'));
if(tocPanel)tocPanel.addEventListener('click',e=>{{if(e.target.tagName==='A')tocPanel.classList.remove('open')}});
const progress=document.getElementById('progress'),toTop=document.getElementById('to-top');
addEventListener('scroll',()=>{{
  const h=document.documentElement,max=h.scrollHeight-h.clientHeight;
  progress.style.width=(max>0?h.scrollTop/max*100:0)+'%';
  toTop.classList.toggle('show',h.scrollTop>600);
}},{{passive:true}});
toTop.addEventListener('click',()=>scrollTo({{top:0,behavior:'smooth'}}));
document.querySelectorAll('.codeblock .copy').forEach(btn=>btn.addEventListener('click',async()=>{{
  const code=btn.closest('.codeblock').querySelector('code').innerText;
  try{{await navigator.clipboard.writeText(code);btn.textContent='已复制'}}catch(e){{btn.textContent='复制失败'}}
  setTimeout(()=>btn.textContent='复制',1600);
}}));
</script>
</body>
</html>
"""


def build_posts(data):
    built = []
    for a in data.get("articles", []):
        slug = a.get("slug")
        if not slug or str(a.get("url", "")).startswith("http"):
            continue  # 外链文章（如全译类直链 Kimi 原页）不生成站内页
        src = ROOT / "content" / f"{slug}.md"
        if not src.exists():
            existing = ROOT / "posts" / f"{slug}.html"
            if existing.exists():
                print(f"保留 {slug}：content/{slug}.md 不存在，沿用现有 posts/{slug}.html（无可编辑源，改版式前先补源）")
                continue
            raise SystemExit(f"中止：{slug} 的 content/{slug}.md 与 posts/{slug}.html 都不存在，首页会链向死链；先从仓库同步或补源再构建")
        out = ROOT / "posts" / f"{slug}.html"
        out.parent.mkdir(exist_ok=True)
        if slug == "quadratic-bc":
            out.write_text(render_quadratic(a), encoding="utf-8")
        else:
            out.write_text(
                render_post(a, src.read_text(encoding="utf-8")), encoding="utf-8"
            )
        built.append(slug)
    return built



def render_quadratic(article):
    """按博客风格重建的二次函数交互演示页（参数与原页一致）。"""
    tags = article.get("tags", [])
    tag_html = "".join(
        f'<span class="tag" style="--h:{hue_of(t)}">{esc(t)}</span>' for t in tags
    )
    meta = " · ".join(
        x for x in [esc(article.get("date", "")), esc(article.get("source", ""))] if x
    )
    original = article.get("original_url", "")
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(article.get('title', ''))} · 个人博客</title>
<meta name="description" content="{esc(article.get('summary', ''))}">
<script>try{{var t=localStorage.getItem('aiblog-theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<style>{POST_CSS}
.demo{{background:var(--surface);border:1px solid var(--border);border-radius:20px;padding:20px;margin:0 0 28px}}
.demo h3{{margin:0 0 4px;font-size:16px}}
.demo .hint{{color:var(--muted);font-size:13.5px;margin:0 0 14px}}
#plot{{width:100%;height:auto;display:block}}
.legend{{display:flex;gap:18px;font-size:13px;color:var(--muted);margin:10px 2px 0}}
.legend i{{display:inline-block;width:22px;height:3px;border-radius:2px;vertical-align:middle;margin-right:6px}}
.controls{{margin-top:22px}}
.a-row{{display:flex;align-items:baseline;gap:14px}}
.a-label{{font-size:15px;color:var(--muted)}}
#a-value{{font-family:Georgia,serif;font-size:34px;color:var(--accent);min-width:110px}}
input[type=range]{{width:100%;accent-color:var(--accent);height:32px}}
.scale{{display:flex;justify-content:space-between;color:var(--muted);font-size:12.5px;margin-top:-4px}}
.presets{{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0}}
.preset{{padding:6px 16px;border:1px solid var(--border);border-radius:999px;background:transparent;color:var(--text);font-size:14px;cursor:pointer}}
.preset.active{{background:var(--text);color:var(--bg);border-color:var(--text)}}
.exact{{display:flex;flex-wrap:wrap;gap:10px;align-items:center;font-size:14px;color:var(--muted)}}
.exact input{{width:130px;padding:8px 12px;border:1px solid var(--border);border-radius:10px;background:var(--bg);color:var(--text);font-size:15px}}
.btn{{padding:8px 18px;border:1px solid var(--border);border-radius:999px;background:transparent;color:var(--text);font-size:14px;cursor:pointer}}
.btn:hover{{border-color:var(--accent);color:var(--accent)}}
.readouts{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:0 0 28px}}
.readout{{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:14px 18px}}
.readout p{{margin:0;color:var(--muted);font-size:12.5px;letter-spacing:.06em}}
.readout strong{{display:block;font-size:17px;margin-top:4px;font-weight:600}}
.result{{display:flex;flex-wrap:wrap;align-items:center;gap:12px;background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:16px 20px;margin:0 0 28px}}
.result .count{{font-family:"Songti SC","STSong",Georgia,serif;font-size:22px}}
.badge-ok,.badge-no{{font-size:12.5px;border-radius:999px;padding:3px 12px}}
.badge-ok{{color:#166534;background:rgba(34,197,94,.14);border:1px solid rgba(34,197,94,.35)}}
.badge-no{{color:#991b1b;background:rgba(239,68,68,.10);border:1px solid rgba(239,68,68,.3)}}
@media(prefers-color-scheme:dark){{:root:not([data-theme="light"]) .badge-ok{{color:#86efac}}:root:not([data-theme="light"]) .badge-no{{color:#fca5a5}}}}
:root[data-theme="dark"] .badge-ok{{color:#86efac}}
:root[data-theme="dark"] .badge-no{{color:#fca5a5}}
#points{{color:var(--muted);font-size:14.5px}}
.conclusion{{border-left:3px solid var(--accent);padding:4px 0 4px 20px;margin:0 0 28px}}
.conclusion p{{margin:0 0 8px}}
.conclusion .formula{{font-family:Georgia,serif;font-size:21px}}
details{{background:var(--surface);border:1px solid var(--border);border-radius:16px;padding:16px 22px;margin:0 0 28px}}
summary{{cursor:pointer;font-weight:600}}
details .body{{margin-top:12px;font-size:15.5px;line-height:1.85}}
.crit{{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin-top:14px}}
.crit div{{border:1px solid var(--border);border-radius:14px;padding:14px 16px;font-size:14px}}
.crit strong{{display:block;margin-bottom:6px}}
</style>
</head>
<body>
<div class="ambient" aria-hidden="true"><div class="orb orb1"></div><div class="orb orb2"></div></div>
<div class="topbar"><div class="topbar-in"><a class="back" href="../index.html">← 个人博客</a><span class="top-title">二次函数与线段 BC 的交点</span>
<button class="top-btn" id="theme" aria-label="切换深浅色" title="切换深浅色"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button></div></div>
<main>
<header>
<span class="eyebrow">二次函数 · 参数实验</span>
<h1>抛物线与线段 BC 的交点</h1>
<p class="meta">{meta} · y = a(x + 1)(x − 3)，a ≠ 0</p>
<p class="tags">{tag_html}</p>
</header>
<section class="demo" style="margin-top:36px">
<h3>函数图象</h3>
<p class="hint">拖动滑块，观察抛物线如何穿过线段 BC（B(0, 4) 到 C(5, 4)）。红色圆点表示当前实际交点。</p>
<canvas id="plot" width="720" height="600"></canvas>
<div class="legend"><span><i style="background:#dc2626"></i>抛物线</span><span><i style="background:#16a34a"></i>线段 BC</span></div>
<div class="controls">
<div class="a-row"><span class="a-label">参数 a =</span><span id="a-value">1/3</span></div>
<input id="slider" type="range" min="-3" max="3" step="0.01" value="0.333333" aria-label="参数 a，范围负 3 到 3，不包含 0">
<div class="scale"><span>−3</span><span>0（跳过）</span><span>3</span></div>
<div class="presets" id="presets"></div>
<div class="exact">
<label>精确输入 a（−10 到 10，且不为 0）<input id="exact" type="number" step="any" value="0.333333"></label>
<button class="btn" id="apply">应用</button>
<button class="btn" id="play">播放变化</button>
<button class="btn" id="reset">复位</button>
</div>
</div>
</section>
<div class="result"><span class="count" id="count"></span><span id="badge"></span><span id="points"></span></div>
<div class="readouts">
<div class="readout"><p>与 x 轴交点</p><strong>(−1, 0)、(3, 0)</strong></div>
<div class="readout"><p>顶点</p><strong id="vertex"></strong></div>
<div class="readout"><p>开口</p><strong id="opening"></strong></div>
</div>
<section class="conclusion">
<p>原题结论：抛物线与线段 BC 恰有一个公共点时，</p>
<p class="formula">a &lt; −4/3 &nbsp;或&nbsp; a = −1 &nbsp;或&nbsp; a ≥ 1/3</p>
<p>特别注意：a = −1 是孤立值；a = −4/3 时有两个交点，不能取。</p>
</section>
<details>
<summary>查看图象分析与临界值</summary>
<div class="body">
<p>a &gt; 0 时开口向上，顶点 (1, −4a) 在 x 轴下方。恰有一个交点等价于抛物线在 x = 5 处的函数值不小于 4，即 12a ≥ 4，也就是 a ≥ 1/3；此时另一根落在线段之外。</p>
<p>a &lt; 0 时开口向下，顶点 (1, −4a) 升到 x 轴上方。y = 4 过顶点时 a = −1，相切于一点；a &lt; −4/3 时只有右侧下降分支穿过线段一次；−4/3 &lt; a &lt; 0 且 a ≠ −1 时则穿过两次或零次。</p>
<div class="crit">
<div><strong>a = −4/3</strong>交于 B(0, 4) 与 (2, 4)，共两个交点，排除。</div>
<div><strong>a = −1</strong>顶点 (1, 4) 恰在线段上，相切一点，保留。</div>
<div><strong>a = 1/3</strong>另一根在线段外，仅交于 C(5, 4)，保留。</div>
</div>
</div>
</details>
<footer><span>交点坐标由 a(x + 1)(x − 3) = 4 实时求解</span><a href="{esc(original)}" target="_blank" rel="noopener">查看 Kimi 原页 ↗</a></footer>
</main>
<script>
const X_MIN=-4.6,X_MAX=6.8,Y_MIN=-11,Y_MAX=15;
let a=1/3,playing=false,raf=null;
const canvas=document.getElementById('plot'),ctx=canvas.getContext('2d');
const slider=document.getElementById('slider'),exact=document.getElementById('exact');
const PRESETS=[[-2,'−2'],[-4/3,'−4/3'],[-1.2,'−1.2'],[-1,'−1'],[-0.5,'−0.5'],[1/3,'1/3'],[1,'1']];
const presetsEl=document.getElementById('presets');
for(const [v,label] of PRESETS){{
  const b=document.createElement('button');b.className='preset';b.textContent=label;b.dataset.v=v;
  b.addEventListener('click',()=>setA(v));presetsEl.appendChild(b);
}}
function fmt(x,d=3){{const s=x.toFixed(d);return s.replace(/\\.?0+$/,'')||'0'}}
function intersections(a){{
  const disc=16*a*(a+1);if(disc<0)return[];
  const r=Math.sqrt(1+1/a),xs=disc===0?[1]:[1-2*r,1+2*r];
  return xs.filter(x=>x>=-1e-9&&x<=5+1e-9).map(x=>[x,4]);
}}
function draw(){{
  const W=canvas.width,H=canvas.height,pad=34;
  const px=x=>pad+(x-X_MIN)/(X_MAX-X_MIN)*(W-2*pad);
  const py=y=>H-pad-(y-Y_MIN)/(Y_MAX-Y_MIN)*(H-2*pad);
  const dark=document.documentElement.dataset.theme==='dark'||(!document.documentElement.dataset.theme&&matchMedia('(prefers-color-scheme: dark)').matches);
  ctx.clearRect(0,0,W,H);
  ctx.lineWidth=1;ctx.font='12px sans-serif';
  for(let x=Math.ceil(X_MIN);x<=X_MAX;x++){{
    ctx.strokeStyle=dark?'rgba(255,255,255,.07)':'rgba(0,0,0,.06)';
    ctx.beginPath();ctx.moveTo(px(x),pad);ctx.lineTo(px(x),H-pad);ctx.stroke();
    ctx.fillStyle=dark?'#a49e90':'#6f6a5f';ctx.textAlign='center';
    ctx.fillText(x===0?'O':x,px(x),py(0)+16);
  }}
  for(let y=Math.ceil(Y_MIN);y<=Y_MAX;y++){{
    ctx.strokeStyle=dark?'rgba(255,255,255,.07)':'rgba(0,0,0,.06)';
    ctx.beginPath();ctx.moveTo(pad,py(y));ctx.lineTo(W-pad,py(y));ctx.stroke();
    if(y%2===0&&y!==0){{ctx.fillStyle=dark?'#a49e90':'#6f6a5f';ctx.textAlign='right';ctx.fillText(y,px(0)-7,py(y)+4);}}
  }}
  ctx.strokeStyle=dark?'rgba(255,255,255,.4)':'rgba(0,0,0,.45)';ctx.lineWidth=1.4;
  ctx.beginPath();ctx.moveTo(pad,py(0));ctx.lineTo(W-pad,py(0));ctx.stroke();
  ctx.beginPath();ctx.moveTo(px(0),pad);ctx.lineTo(px(0),H-pad);ctx.stroke();
  ctx.strokeStyle='#dc2626';ctx.lineWidth=2.6;ctx.beginPath();
  let started=false;
  for(let i=0;i<=400;i++){{
    const x=X_MIN+(X_MAX-X_MIN)*i/400,y=a*(x+1)*(x-3);
    if(y<Y_MIN-2||y>Y_MAX+2){{started=false;continue}}
    if(!started){{ctx.moveTo(px(x),py(y));started=true}}else ctx.lineTo(px(x),py(y));
  }}
  ctx.stroke();
  ctx.strokeStyle='#16a34a';ctx.lineWidth=4;ctx.lineCap='round';
  ctx.beginPath();ctx.moveTo(px(0),py(4));ctx.lineTo(px(5),py(4));ctx.stroke();
  ctx.fillStyle=dark?'#f3f1ea':'#171410';ctx.font='600 14px sans-serif';ctx.textAlign='center';
  ctx.fillText('B(0, 4)',px(0),py(4)-12);ctx.fillText('C(5, 4)',px(5),py(4)-12);
  const dot=(x,y,color,r)=>{{ctx.fillStyle=color;ctx.beginPath();ctx.arc(px(x),py(y),r,0,7);ctx.fill()}};
  dot(-1,0,dark?'#f3f1ea':'#171410',4);dot(3,0,dark?'#f3f1ea':'#171410',4);
  dot(1,-4*a,'#7c3aed',4.5);
  for(const [x,y] of intersections(a))dot(x,y,'#dc2626',6);
}}
function render(){{
  const label=Math.abs(a-1/3)<1e-9?'1/3':(Math.abs(a+4/3)<1e-9?'−4/3':fmt(a,2).replace('-','−'));
  document.getElementById('a-value').textContent=label;
  document.getElementById('vertex').textContent='(1, '+fmt(-4*a).replace('-','−')+')';
  document.getElementById('opening').textContent=(a>0?'向上':'向下')+'，|a| = '+Math.abs(a).toFixed(3);
  const pts=intersections(a);
  document.getElementById('count').textContent=pts.length+' 个公共点';
  const badge=document.getElementById('badge');
  badge.textContent=pts.length===1?"符合「恰有一个」":"不符合「恰有一个」";
  badge.className=pts.length===1?'badge-ok':'badge-no';
  document.getElementById('points').textContent=pts.map((p,i)=>'P'+(i+1)+' ('+fmt(p[0])+', 4)').join('　');
  document.querySelectorAll('.preset').forEach(b=>b.classList.toggle('active',Math.abs(parseFloat(b.dataset.v)-a)<1e-9));
  if(document.activeElement!==exact)exact.value=fmt(a,6);
  if(document.activeElement!==slider)slider.value=Math.max(-3,Math.min(3,a));
  draw();
}}
function setA(v){{
  if(!isFinite(v)||v===0)return;
  a=Math.max(-10,Math.min(10,v));render();
}}
slider.addEventListener('input',()=>{{
  let v=parseFloat(slider.value);
  if(v===0)v=slider.dataset.prev&&parseFloat(slider.dataset.prev)>0?-0.01:0.01;
  slider.dataset.prev=v;setA(v);
}});
document.getElementById('apply').addEventListener('click',()=>setA(parseFloat(exact.value)));
document.getElementById('reset').addEventListener('click',()=>{{stopPlay();setA(1/3)}});
const playBtn=document.getElementById('play');
function stopPlay(){{playing=false;if(raf)cancelAnimationFrame(raf);playBtn.textContent='播放变化'}}
playBtn.addEventListener('click',()=>{{
  if(playing){{stopPlay();return}}
  playing=true;playBtn.textContent='暂停';
  let t=Math.asin(Math.max(-1,Math.min(1,a/3)));
  const step=()=>{{
    if(!playing)return;
    t+=0.008;let v=3*Math.sin(t);
    if(Math.abs(v)<0.02)v=v<0?-0.02:0.02;
    setA(v);raf=requestAnimationFrame(step);
  }};
  step();
}});
document.getElementById('theme').addEventListener('click',()=>{{
  const root=document.documentElement;
  const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;
  root.dataset.theme=dark?'light':'dark';
  try{{localStorage.setItem('aiblog-theme',root.dataset.theme)}}catch(e){{}}
  draw();
}});
render();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()
