#!/usr/bin/env python3
"""由 recommendations.json（并自动对照 ../articles.json）确定性生成推荐首页 index.html 与 README.md。
仅使用 Python 标准库，视觉风格与主博客保持一致。
"""
import html
import json
from pathlib import Path
from urllib.parse import quote

DIR = Path(__file__).resolve().parent
ROOT = DIR.parent

CAT_HUES = {
    "新闻": 212,
    "论文": 265,
    "跨领域": 32,
}


def esc(s):
    return html.escape(str(s or ""), quote=True)


def load_blog_map():
    articles_path = ROOT / "articles.json"
    if not articles_path.exists():
        return {}
    data = json.loads(articles_path.read_text(encoding="utf-8"))
    mapping = {}
    for a in data.get("articles", []):
        slug = a.get("slug")
        if slug:
            url = a.get("url", "")
            # Resolve relative blog URLs from recommendations/ subdirectory
            if url and not url.startswith(("http://", "https://", "/")):
                resolved = "../" + url.lstrip("./")
            else:
                resolved = url
            mapping[slug] = {
                "title": a.get("title", slug),
                "url": resolved,
                "raw_url": url,
                "date": a.get("date", ""),
            }
    return mapping


def issue_html_href(md_filename: str) -> str:
    if md_filename.endswith(".md"):
        name = md_filename[:-3] + ".html"
    else:
        name = md_filename
    return quote(name)


def render_readme(data, blog_map):
    issues = data.get("issues", [])
    items = data.get("items", [])

    done_count = sum(1 for it in items if it.get("blog_slug") in blog_map)
    todo_count = len(items) - done_count

    lines = [
        "# 阅读推荐汇总（公开脱敏版）",
        "",
        "围绕具体且可检验的技术与系统问题，按“新闻、论文、跨领域作品各一项”整理的轻量阅读推荐合集。每条外部入口均经实际访问核验；这里不是待办清单，未读条目仅作备选。",
        "",
        f"- 网页版推荐首页：[index.html](https://jiangtaowoo.github.io/AIblog/recommendations/)",
        f"- 结构化 JSON（供工具读取）：[recommendations.json](recommendations.json)",
        f"- 当前进度：**{len(issues)} 期专题 · {len(items)} 条精选 · {done_count} 篇已整理进博客 · {todo_count} 篇待整理**",
        "",
        "---",
        "",
        "## 全部推荐条目速查表（按期次倒序）",
        "",
        "| 期次 | 类别 | 题名与原文入口 | 作者/机构·日期 | 一句话入选理由 | 博客已整理 | 所属专题 |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for it in items:
        extras = ""
        if it.get("extra_links"):
            extra_parts = [f"[{el['label']}]({el['url']})" for el in it["extra_links"]]
            extras = "（" + " / ".join(extra_parts) + "）"
        title_cell = f"[{it['title']}]({it['url']}){extras}"

        slug = it.get("blog_slug", "")
        if slug and slug in blog_map:
            b = blog_map[slug]
            blog_cell = f"已整理：[{b['title']}]({b['url']})"
        else:
            blog_cell = "待整理"

        issue_cell = f"[{it['issue_title']}]({it['issue_file']})"
        lines.append(
            f"| {it['issue_date']} | {it['category']} | {title_cell} | {it['author_date']} | {it['summary']} | {blog_cell} | {issue_cell} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 各期专题目录",
        "",
    ])
    for iss in issues:
        lines.append(f"- **{iss['date']}**｜[{iss['title']}]({iss['file']})")
        lines.append(f"  - 关注问题：{iss['question']}")

    lines.append("")
    return "\n".join(lines)


def render_html(data, blog_map):
    site = data.get("site", {})
    title = site.get("title", "阅读推荐")
    subtitle = site.get("subtitle", "")
    blog_home = site.get("blog_home", "../")
    issues = data.get("issues", [])
    items = data.get("items", [])

    done_count = sum(1 for it in items if it.get("blog_slug") in blog_map)
    todo_count = len(items) - done_count

    issue_cards = []
    for iss in issues:
        md_file = iss["file"]
        html_href = issue_html_href(md_file)
        issue_cards.append(
            f'<div class="issue-card">'
            f'<div class="issue-meta"><span class="issue-date">{esc(iss["date"])}</span>'
            f'<span class="issue-budget">参考预算 {esc(iss.get("budget", "30 分钟"))}</span></div>'
            f'<h3>{esc(iss["title"])}</h3>'
            f'<p class="issue-q">{esc(iss["question"])}</p>'
            f'<div class="issue-links">'
            f'<a href="{html_href}">阅读当期导读 →</a>'
            f'<a href="{quote(md_file)}" class="muted-link">Markdown 原文</a>'
            f'</div></div>'
        )

    cards = []
    for idx, it in enumerate(items):
        cat = it.get("category", "其他")
        hue = CAT_HUES.get(cat, 250)
        slug = it.get("blog_slug", "")
        blog_info = blog_map.get(slug) if slug else None
        status = "done" if blog_info else "todo"

        status_badge = (
            '<span class="status-pill done">✓ 已整理进博客</span>'
            if blog_info
            else '<span class="status-pill todo">待整理</span>'
        )
        primary_badge = (
            '<span class="primary-pill">当期首选</span>'
            if it.get("primary_action")
            else ""
        )

        extra_btns = []
        for el in it.get("extra_links", []):
            extra_btns.append(
                f'<a class="btn-ghost" href="{esc(el["url"])}" target="_blank" rel="noopener">{esc(el["label"])} ↗</a>'
            )

        blog_btn = ""
        if blog_info:
            ext = ' target="_blank" rel="noopener"' if blog_info["url"].startswith("http") else ""
            blog_btn = (
                f'<a class="btn-blog" href="{esc(blog_info["url"])}"{ext}>'
                f'读博客版：{esc(blog_info["title"])} ↗</a>'
            )

        search_blob = " ".join([
            it.get("title", ""),
            it.get("summary", ""),
            it.get("where_to_start", ""),
            it.get("author_date", ""),
            it.get("issue_title", ""),
            cat,
            "已整理" if blog_info else "待整理",
            blog_info["title"] if blog_info else "",
        ]).lower()

        cards.append(
            f'<article class="card" data-category="{esc(cat)}" data-status="{status}" '
            f'data-issue="{esc(it["issue_date"])}" data-search="{esc(search_blob)}" '
            f'style="animation-delay:{min(idx * 55, 440)}ms">'
            f'<div class="card-body">'
            f'<div class="card-top">'
            f'<span class="cat-tag" style="--h:{hue}"><span class="dot"></span>{esc(cat)}</span>'
            f'{status_badge}{primary_badge}'
            f'<span class="date-label">{esc(it["issue_date"])}</span>'
            f'</div>'
            f'<h2><a class="title-link" href="{esc(it["url"])}" target="_blank" rel="noopener">{esc(it["title"])} <span class="arrow" aria-hidden="true">↗</span></a></h2>'
            f'<p class="author">{esc(it["author_date"])} · 预计 {esc(it["duration"])}</p>'
            f'<p class="summary">{esc(it["summary"])}</p>'
            f'<p class="start-tip"><strong>从哪开始：</strong>{esc(it["where_to_start"])}</p>'
            f'<div class="card-actions">'
            f'<a class="btn-primary" href="{esc(it["url"])}" target="_blank" rel="noopener">打开原文 ↗</a>'
            f'{"".join(extra_btns)}'
            f'<a class="btn-ghost" href="{issue_html_href(it["issue_file"])}">专题导读</a>'
            f'</div>'
            f'{blog_btn}'
            f'</div></article>'
        )

    stats = f"{len(issues)} 期专题 · {len(items)} 条精选 · {done_count} 篇已整理进博客 · {todo_count} 篇待整理"

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} · 个人博客</title>
<meta name="description" content="{esc(subtitle)}">
<script>try{{var t=localStorage.getItem('aiblog-theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<style>
:root{{--bg:#f6f4ef;--surface:rgba(255,255,255,.76);--surface-solid:#fff;--text:#171410;--muted:#6f6a5f;--border:rgba(23,20,16,.09);--accent:#6d28d9;--green:#15803d;--green-bg:rgba(21,128,61,.10);--amber:#b45309;--amber-bg:rgba(180,83,9,.10);--shadow:0 1px 2px rgba(23,20,16,.05),0 12px 32px -12px rgba(23,20,16,.14);--glow1:rgba(167,139,250,.16);--glow2:rgba(249,168,212,.13);--glow3:rgba(125,211,252,.12)}}
@media(prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#0d0c11;--surface:rgba(255,255,255,.045);--surface-solid:#17161d;--text:#f3f1ea;--muted:#a49e90;--border:rgba(255,255,255,.09);--accent:#a78bfa;--green:#4ade80;--green-bg:rgba(74,222,128,.12);--amber:#fbbf24;--amber-bg:rgba(251,191,36,.12);--shadow:0 1px 2px rgba(0,0,0,.4),0 16px 40px -16px rgba(0,0,0,.6);--glow1:rgba(124,58,237,.16);--glow2:rgba(219,39,119,.11);--glow3:rgba(14,116,233,.11)}}}}
:root[data-theme="dark"]{{--bg:#0d0c11;--surface:rgba(255,255,255,.045);--surface-solid:#17161d;--text:#f3f1ea;--muted:#a49e90;--border:rgba(255,255,255,.09);--accent:#a78bfa;--green:#4ade80;--green-bg:rgba(74,222,128,.12);--amber:#fbbf24;--amber-bg:rgba(251,191,36,.12);--shadow:0 1px 2px rgba(0,0,0,.4),0 16px 40px -16px rgba(0,0,0,.6);--glow1:rgba(124,58,237,.16);--glow2:rgba(219,39,119,.11);--glow3:rgba(14,116,233,.11)}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--text);font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;line-height:1.65;-webkit-font-smoothing:antialiased;transition:background .35s,color .35s}}
.ambient{{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:0}}
.ambient::before{{content:"";position:absolute;inset:0;background-image:linear-gradient(var(--border) 1px,transparent 1px),linear-gradient(90deg,var(--border) 1px,transparent 1px);background-size:56px 56px;mask-image:radial-gradient(ellipse 90% 55% at 50% 0%,#000 30%,transparent 75%);opacity:.5}}
.orb{{position:absolute;border-radius:50%;filter:blur(70px)}}
.orb1{{width:520px;height:520px;background:var(--glow1);top:-260px;left:-120px}}
.orb2{{width:460px;height:460px;background:var(--glow2);top:-200px;right:-140px}}
.orb3{{width:380px;height:380px;background:var(--glow3);top:180px;left:42%}}
main{{position:relative;z-index:1;max-width:1040px;margin:0 auto;padding:0 20px 72px}}
.topbar{{display:flex;align-items:center;justify-content:space-between;gap:12px;padding:24px 0 0;flex-wrap:wrap}}
.nav-links{{display:flex;align-items:center;gap:10px;flex-wrap:wrap}}
.nav-pill{{display:inline-flex;align-items:center;gap:6px;font-size:13px;color:var(--muted);text-decoration:none;border:1px solid var(--border);border-radius:999px;padding:6px 14px;background:var(--surface);backdrop-filter:blur(8px);transition:all .2s}}
.nav-pill:hover{{color:var(--text);border-color:var(--accent)}}
#theme{{width:40px;height:40px;border-radius:50%;border:1px solid var(--border);background:var(--surface);backdrop-filter:blur(8px);color:var(--text);cursor:pointer;display:grid;place-items:center;transition:transform .25s,border-color .25s}}
#theme:hover{{transform:rotate(20deg);border-color:var(--accent)}}
#theme svg{{width:18px;height:18px}}
header{{padding:38px 0 28px}}
.eyebrow{{display:inline-flex;align-items:center;gap:8px;font-size:12px;letter-spacing:.2em;text-transform:uppercase;color:var(--muted);border:1px solid var(--border);border-radius:999px;padding:5px 14px;background:var(--surface)}}
.eyebrow::before{{content:"";width:7px;height:7px;border-radius:50%;background:var(--accent)}}
h1{{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:clamp(40px,7vw,66px);line-height:1.1;margin:18px 0 12px;font-weight:700}}
h1 .grad{{color:var(--accent)}}
.subtitle{{font-size:clamp(15.5px,2.2vw,18px);color:var(--muted);margin:0 0 16px;max-width:680px}}
.stats{{font-size:13.5px;color:var(--muted);letter-spacing:.03em;margin:0}}
.section-label{{font-size:12px;letter-spacing:.18em;text-transform:uppercase;color:var(--muted);margin:0 0 12px}}
.issues-grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:14px;margin-bottom:26px}}
.issue-card{{background:var(--surface);backdrop-filter:blur(10px);border:1px solid var(--border);border-radius:18px;padding:18px 20px;box-shadow:var(--shadow)}}
.issue-meta{{display:flex;align-items:center;justify-content:space-between;font-size:12px;color:var(--muted);margin-bottom:6px}}
.issue-card h3{{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:18px;margin:0 0 8px}}
.issue-q{{font-size:13.5px;color:var(--muted);margin:0 0 12px;line-height:1.55}}
.issue-links{{display:flex;gap:14px;font-size:13px}}
.issue-links a{{color:var(--accent);text-decoration:none;font-weight:500}}
.issue-links a:hover{{text-decoration:underline}}
.issue-links a.muted-link{{color:var(--muted);font-weight:400}}
.toolbar{{background:var(--surface);backdrop-filter:blur(16px) saturate(1.4);-webkit-backdrop-filter:blur(16px) saturate(1.4);border:1px solid var(--border);border-radius:18px;padding:12px 14px;box-shadow:var(--shadow);margin-bottom:22px}}
.search-wrap{{display:flex;align-items:center;gap:10px}}
.search-wrap svg{{width:18px;height:18px;color:var(--muted);flex:none}}
#search{{flex:1;border:0;outline:0;background:transparent;color:var(--text);font-size:15.5px;padding:6px 0;min-width:0}}
#search::placeholder{{color:var(--muted)}}
#count{{font-size:12.5px;color:var(--muted);white-space:nowrap}}
.chips{{display:flex;flex-wrap:wrap;gap:8px;margin-top:12px}}
.chip{{display:inline-flex;align-items:center;gap:7px;padding:5px 14px;border:1px solid var(--border);border-radius:999px;background:transparent;color:var(--text);font-size:13px;cursor:pointer;transition:all .2s}}
.chip:hover{{border-color:var(--accent);transform:translateY(-1px)}}
.chip.active{{background:var(--text);color:var(--bg);border-color:var(--text)}}
.grid{{display:grid;grid-template-columns:repeat(2,1fr);gap:18px}}
.card{{background:var(--surface);backdrop-filter:blur(10px);border:1px solid var(--border);border-radius:22px;box-shadow:var(--shadow);overflow:hidden;position:relative;animation:rise .55s cubic-bezier(.22,.8,.3,1) both;transition:transform .28s cubic-bezier(.22,.8,.3,1),border-color .28s}}
.card:hover{{transform:translateY(-3px);border-color:rgba(109,40,217,.35)}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.card-body{{display:flex;flex-direction:column;height:100%;padding:22px 24px 20px}}
.card-top{{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:12px}}
.cat-tag{{display:inline-flex;align-items:center;gap:6px;font-size:12px;padding:3px 11px;border-radius:999px;color:hsl(var(--h) 42% 38%);background:hsl(var(--h) 45% 55%/.11);border:1px solid hsl(var(--h) 40% 55%/.22)}}
.cat-tag .dot{{width:6px;height:6px;border-radius:50%;background:hsl(var(--h) 50% 50%)}}
@media(prefers-color-scheme:dark){{:root:not([data-theme="light"]) .cat-tag{{color:hsl(var(--h) 60% 78%)}}}}
:root[data-theme="dark"] .cat-tag{{color:hsl(var(--h) 60% 78%)}}
.status-pill{{font-size:11.5px;padding:3px 10px;border-radius:999px;font-weight:500}}
.status-pill.done{{color:var(--green);background:var(--green-bg)}}
.status-pill.todo{{color:var(--amber);background:var(--amber-bg)}}
.primary-pill{{font-size:11.5px;padding:3px 10px;border-radius:999px;color:var(--bg);background:var(--text)}}
.date-label{{margin-left:auto;font-size:12px;color:var(--muted)}}
.card h2{{font-family:"Songti SC","STSong","Noto Serif SC",Georgia,serif;font-size:19.5px;line-height:1.38;margin:0 0 8px;font-weight:700}}
.title-link{{color:inherit;text-decoration:none}}
.title-link:hover{{color:var(--accent)}}
.arrow{{font-size:15px;color:var(--muted)}}
.author{{font-size:12.5px;color:var(--muted);margin:0 0 12px}}
.summary{{font-size:14.5px;color:var(--text);opacity:.9;margin:0 0 10px}}
.start-tip{{font-size:13px;color:var(--muted);margin:0 0 16px;padding:10px 12px;border-radius:12px;background:rgba(127,127,127,.06)}}
.card-actions{{margin-top:auto;display:flex;flex-wrap:wrap;gap:8px}}
.btn-primary,.btn-ghost{{display:inline-flex;align-items:center;font-size:12.5px;padding:6px 12px;border-radius:10px;text-decoration:none;transition:all .2s}}
.btn-primary{{background:var(--text);color:var(--bg);font-weight:500}}
.btn-primary:hover{{opacity:.88}}
.btn-ghost{{border:1px solid var(--border);color:var(--text);background:transparent}}
.btn-ghost:hover{{border-color:var(--accent);color:var(--accent)}}
.btn-blog{{display:block;margin-top:10px;padding:8px 12px;border-radius:10px;font-size:12.5px;text-decoration:none;color:var(--green);background:var(--green-bg);font-weight:500;transition:opacity .2s}}
.btn-blog:hover{{opacity:.85}}
.noresult{{color:var(--muted);text-align:center;padding:56px 0;grid-column:1/-1}}
footer{{margin-top:52px;padding-top:22px;border-top:1px solid var(--border);color:var(--muted);font-size:13px;display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px}}
footer a{{color:var(--muted)}}
@media(max-width:720px){{.grid,.issues-grid{{grid-template-columns:1fr}}.card-body{{padding:18px}}}}
@media(prefers-reduced-motion:reduce){{.card{{animation:none}}html{{scroll-behavior:auto}}}}
</style>
</head>
<body>
<div class="ambient" aria-hidden="true"><div class="orb orb1"></div><div class="orb orb2"></div><div class="orb orb3"></div></div>
<main>
<nav class="topbar">
  <div class="nav-links">
    <a class="nav-pill" href="{esc(blog_home)}">← 返回博客首页</a>
    <a class="nav-pill" href="README.md">纯文本总表 (MD)</a>
    <a class="nav-pill" href="recommendations.json">JSON 数据</a>
  </div>
  <button id="theme" aria-label="切换深浅色" title="切换深浅色"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>
</nav>
<header>
  <span class="eyebrow">Curated Reading Queue</span>
  <h1>{esc(title)}<span class="grad">.</span></h1>
  <p class="subtitle">{esc(subtitle)}</p>
  <p class="stats">{esc(stats)}</p>
</header>

<p class="section-label">按期次专题</p>
<section class="issues-grid">
  {''.join(issue_cards)}
</section>

<div class="toolbar">
  <div class="search-wrap">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>
    <input id="search" type="search" placeholder="搜索标题、主题、作者、理由…（按 / 搜索，ESC 退出）">
    <span id="count"></span>
  </div>
  <div class="chips">
    <button class="chip active" data-filter="all">全部</button>
    <button class="chip" data-filter="status:todo">待整理 ({todo_count})</button>
    <button class="chip" data-filter="status:done">已整理进博客 ({done_count})</button>
    <button class="chip" data-filter="cat:新闻">新闻</button>
    <button class="chip" data-filter="cat:论文">论文</button>
    <button class="chip" data-filter="cat:跨领域">跨领域</button>
  </div>
</div>

<section class="grid" id="list">
  {''.join(cards)}
  <p class="noresult" id="noresult" hidden>没有匹配的推荐条目，换个筛选条件试试。</p>
</section>

<footer>
  <span>阅读推荐（公开脱敏版）· 供浏览与 Muse 后续整理使用</span>
  <span><a href="README.md">README.md</a> · <a href="recommendations.json">recommendations.json</a></span>
</footer>
</main>
<script>
const search=document.getElementById('search'),cards=[...document.querySelectorAll('.card')],
noresult=document.getElementById('noresult'),count=document.getElementById('count');
let activeFilter='all';
function apply(){{
  const q=search.value.trim().toLowerCase();let shown=0;
  for(const c of cards){{
    let ok=true;
    if(activeFilter.startsWith('status:')) ok=(c.dataset.status===activeFilter.slice(7));
    else if(activeFilter.startsWith('cat:')) ok=(c.dataset.category===activeFilter.slice(4));
    if(ok && q) ok=c.dataset.search.includes(q);
    c.hidden=!ok;if(ok)shown++;
  }}
  noresult.hidden=shown>0;
  count.textContent=shown===cards.length?('共 '+cards.length+' 条'):('显示 '+shown+' / '+cards.length+' 条');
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
  ch.classList.add('active');activeFilter=ch.dataset.filter;apply();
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
    data = json.loads((DIR / "recommendations.json").read_text(encoding="utf-8"))
    blog_map = load_blog_map()

    out_html = DIR / "index.html"
    out_html.write_text(render_html(data, blog_map), encoding="utf-8")

    out_md = DIR / "README.md"
    out_md.write_text(render_readme(data, blog_map), encoding="utf-8")

    print(
        f"recommendations/index.html ({out_html.stat().st_size} B) & README.md ({out_md.stat().st_size} B) 已生成；"
        f"共 {len(data.get('items', []))} 条，已匹配博客文章 {sum(1 for it in data.get('items', []) if it.get('blog_slug') in blog_map)} 篇。"
    )


if __name__ == "__main__":
    main()
