#!/usr/bin/env python3
"""
build_blog.py - turn posts/*.md into a static blog.

Outputs:
  blog/index.html            list of all posts
  blog/<slug>/index.html     one page per post
  blog/posts.json            used by the homepage "Writing" section
  feed.xml                   RSS feed (used by the GitHub profile README)

Run:  pip install markdown && python scripts/build_blog.py
"""
import html
import json
import re
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
OUT = ROOT / "blog"
SITE = "https://arjunvankani.github.io/arjun"
AUTHOR = "Arjun Vankani"


def parse(path: Path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        raise ValueError(f"{path.name}: missing front matter")
    meta = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            v = [t.strip().strip("\"'") for t in v[1:-1].split(",") if t.strip()]
        else:
            v = v.strip("\"'")
        meta[k.strip()] = v
    if str(meta.get("draft", "false")).lower() == "true":
        return None
    slug = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", path.stem)
    body = markdown.markdown(m.group(2), extensions=["fenced_code", "tables", "sane_lists"])
    words = len(re.findall(r"\w+", m.group(2)))
    return {
        "slug": slug,
        "title": meta["title"],
        "date": str(meta["date"]),
        "tags": meta.get("tags", []),
        "summary": meta.get("summary", ""),
        "html": body,
        "minutes": max(1, -(-words // 200)),
    }


CSS = """
:root{--paper:#F4F7FB;--white:#fff;--ink:#121F35;--slate:#5B6B82;--faint:#A7B3C4;--line:#DCE3EE;
--cobalt:#2B59FF;--cobalt-2:#DDE6FF;--amber:#F5A524;--amber-2:#FFF0D3;--mint:#13B88A;
--display:'Bricolage Grotesque',system-ui,sans-serif;--body:'Instrument Sans',system-ui,sans-serif;--mono:ui-monospace,'SFMono-Regular',Menlo,monospace}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--paper);color:var(--ink);font:400 18px/1.7 var(--body);-webkit-font-smoothing:antialiased}
a{color:var(--cobalt)}:focus-visible{outline:3px solid var(--cobalt);outline-offset:3px;border-radius:6px}
.wrap{max-width:1100px;margin:0 auto;padding:0 24px}.narrow{max-width:740px;margin:0 auto}
#progress{position:fixed;top:0;left:0;height:4px;width:0;background:var(--cobalt);z-index:40}
.top .wrap{display:flex;justify-content:space-between;align-items:center;height:76px;gap:12px}
.mark{white-space:nowrap;font:800 17px var(--display);text-decoration:none;color:var(--ink);background:var(--white);border:1.5px solid var(--ink);border-radius:999px;padding:7px 15px}
.top nav{display:flex;gap:4px;background:var(--white);border:1.5px solid var(--ink);border-radius:999px;padding:5px}
.top nav a{text-decoration:none;color:var(--ink);font-size:14.5px;padding:5px 12px;border-radius:999px}
.top nav a:hover{background:var(--ink);color:var(--paper)}
.kicker{display:flex;flex-wrap:wrap;gap:8px;margin:58px 0 18px;padding:0;list-style:none}
.kicker li{font-size:13.5px;background:var(--white);border:1px solid var(--line);border-radius:999px;padding:3px 11px;color:var(--slate)}
.kicker li.t{background:var(--cobalt-2);border-color:transparent;color:var(--ink)}
h1{font:800 clamp(2.2rem,5.6vw,3.9rem)/1.02 var(--display);letter-spacing:-.04em;margin:0 0 22px}
.lede{font-size:1.2rem;color:var(--slate);margin:0 0 34px;max-width:60ch}
.byline{display:flex;align-items:center;gap:12px;padding:16px 0;border-top:1.5px solid var(--ink);border-bottom:1.5px solid var(--ink);margin-bottom:44px;font-size:15px}
.byline .dot{width:36px;height:36px;border-radius:50%;background:var(--amber);border:1.5px solid var(--ink);display:grid;place-items:center;font:800 14px var(--display)}
.byline span{color:var(--slate)}
article{font-size:18.5px}article>*:first-child{margin-top:0}
article h2{font:800 1.7rem/1.15 var(--display);letter-spacing:-.025em;margin:52px 0 14px}
article h3{font:700 1.25rem/1.25 var(--display);margin:36px 0 10px}
article p,article li{color:#26364F}article strong{color:var(--ink)}
article code{font-family:var(--mono);font-size:.84em;background:var(--cobalt-2);padding:2px 6px;border-radius:6px}
article pre{background:var(--ink);color:#E6ECF5;border-radius:16px;padding:20px 22px;overflow-x:auto;box-shadow:6px 6px 0 var(--amber);font-size:15px;line-height:1.6}
article pre code{background:none;padding:0;color:inherit}
article blockquote{margin:28px 0;padding:18px 22px;background:var(--amber-2);border-left:5px solid var(--amber);border-radius:0 14px 14px 0}
article blockquote p{margin:0}
article table{border-collapse:collapse;width:100%;font-size:16px;margin:24px 0;background:var(--white);border:1.5px solid var(--ink);border-radius:12px;overflow:hidden}
article th,article td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line)}article th{background:var(--cobalt-2)}
article img{max-width:100%;border-radius:14px;border:1.5px solid var(--ink)}
.cta{margin:64px 0 0;background:var(--white);border:1.5px solid var(--ink);border-radius:22px;padding:26px;box-shadow:8px 8px 0 var(--ink)}
.cta h2{font:800 1.6rem/1.1 var(--display);letter-spacing:-.03em;margin:0 0 8px}.cta p{margin:0 0 18px;color:var(--slate)}
.btns{display:flex;flex-wrap:wrap;gap:10px}
.btn{font-weight:600;font-size:15.5px;color:var(--ink);text-decoration:none;border:1.5px solid var(--ink);border-radius:999px;padding:10px 18px;background:var(--white);box-shadow:3px 3px 0 var(--ink)}
.btn.main{background:var(--amber)}.btn:hover{transform:translate(2px,2px);box-shadow:1px 1px 0 var(--ink)}
.pn{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-top:40px}
.pn a{display:block;text-decoration:none;color:var(--ink);background:var(--white);border:1.5px solid var(--line);border-radius:16px;padding:16px 18px}
.pn a:hover{border-color:var(--ink)}.pn small{color:var(--slate);display:block;font-size:13px}.pn b{font:700 1.05rem/1.3 var(--display)}
.pn .next{text-align:right}
.hero-b{padding:60px 0 20px}.hero-b h1{font-size:clamp(2.8rem,8vw,6rem);line-height:.92;margin-bottom:18px}
.hero-b p{color:var(--slate);max-width:56ch;margin:0}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:30px 0 10px}
.filters button{font:500 14px var(--body);color:var(--ink);background:var(--white);border:1.5px solid var(--line);border-radius:999px;padding:6px 14px;cursor:pointer}
.filters button[aria-pressed=true]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.posts{list-style:none;margin:10px 0 0;padding:0}
.posts li a{display:grid;grid-template-columns:120px minmax(0,1fr) 90px;gap:24px;padding:26px 0;border-bottom:1.5px dashed var(--line);text-decoration:none;color:var(--ink);align-items:baseline}
.posts time,.posts .m{color:var(--slate);font-size:14px}.posts .m{text-align:right}
.posts h2{font:700 1.4rem/1.2 var(--display);letter-spacing:-.02em;margin:0 0 6px}
.posts p{margin:0;color:var(--slate);font-size:16px}
.posts li a:hover h2{color:var(--cobalt)}
.posts .tg{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}.posts .tg span{font-size:12.5px;background:var(--cobalt-2);border-radius:999px;padding:2px 9px}
footer{border-top:1.5px solid var(--ink);margin-top:90px;padding:24px 0 44px;font-size:14px;color:var(--slate)}
footer .wrap{display:flex;justify-content:space-between;flex-wrap:wrap;gap:10px}footer a{color:var(--ink)}
@media (max-width:700px){.top nav a.x{display:none}.mark{font-size:15px;padding:6px 12px}.top nav a{padding:5px 9px;font-size:14px}.posts li a{grid-template-columns:1fr;gap:2px}.posts .m{text-align:left}.pn{grid-template-columns:1fr}.pn .next{text-align:left}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}.btn:hover{transform:none}}
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,800'
         '&family=Instrument+Sans:wght@400;500;600&display=swap" rel="stylesheet">')

PROGRESS_JS = """<script>(()=>{const b=document.getElementById('progress');if(!b)return;const f=()=>{const h=document.documentElement;
const m=h.scrollHeight-h.clientHeight;b.style.width=(m>0?h.scrollTop/m*100:0)+'%'};addEventListener('scroll',f,{passive:true});f()})();</script>"""


def nice(d):
    return datetime.strptime(d, "%Y-%m-%d").strftime("%-d %b %Y")


def page(title, desc, body, url, depth, kind="article"):
    up = "../" * depth
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:type" content="{kind}"><meta name="twitter:card" content="summary">
<meta property="og:image" content="{SITE}/images/arjun.jpg"><meta name="theme-color" content="#F4F7FB">
<link rel="canonical" href="{url}">
<link rel="alternate" type="application/rss+xml" title="Arjun Vankani - blog" href="{SITE}/feed.xml">
{FONTS}<style>{CSS}</style></head><body>
<div id="progress" aria-hidden="true"></div>
<header class="top"><div class="wrap"><a class="mark" href="{up}index.html">Arjun Vankani</a>
<nav aria-label="Site"><a href="{up}index.html">Home</a><a href="{up}blog/index.html">Blog</a><a class="x" href="{up}feed.xml">RSS</a><a href="{up}index.html#hello">Contact</a></nav></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap"><span>&copy; {datetime.now().year} {AUTHOR}, AI Engineer</span>
<span><a href="{up}index.html">Portfolio</a> &middot; <a href="{up}blog/index.html">All posts</a> &middot; <a href="{up}feed.xml">RSS</a></span></div></footer>
{PROGRESS_JS}</body></html>"""


CTA = ('<section class="cta"><h2>Hiring for agents?</h2><p>I\'m Arjun, an AI engineer building multi-agent systems, RAG, '
       'text-to-SQL and evals in production. I\'m open to AI Agent, ML and Forward-Deployed Engineer roles.</p>'
       '<div class="btns"><a class="btn main" href="mailto:vankaniarjun0103@gmail.com">Email me</a>'
       '<a class="btn" href="../../Arjun_Vankani_Resume.pdf">Résumé</a><a class="btn" href="../../index.html">See my work</a></div></section>')


def main():
    posts = [p for p in (parse(f) for f in sorted(POSTS.glob("*.md"))) if p]
    posts.sort(key=lambda p: p["date"], reverse=True)
    OUT.mkdir(exist_ok=True)

    for i, p in enumerate(posts):
        d = OUT / p["slug"]
        d.mkdir(exist_ok=True)
        tags = "".join(f'<li class="t">{html.escape(t)}</li>' for t in p["tags"])
        newer = posts[i - 1] if i > 0 else None
        older = posts[i + 1] if i + 1 < len(posts) else None
        pn = '<nav class="pn" aria-label="More posts">'
        pn += (f'<a href="../{older["slug"]}/index.html"><small>Older post</small><b>{html.escape(older["title"])}</b></a>' if older else '<span></span>')
        pn += (f'<a class="next" href="../{newer["slug"]}/index.html"><small>Newer post</small><b>{html.escape(newer["title"])}</b></a>' if newer else '<span></span>')
        pn += '</nav>'
        body = (f'<div class="narrow"><ul class="kicker"><li>{nice(p["date"])}</li><li>{p["minutes"]} min read</li>{tags}</ul>'
                f'<h1>{html.escape(p["title"])}</h1>'
                + (f'<p class="lede">{html.escape(p["summary"])}</p>' if p["summary"] else '')
                + '<div class="byline"><div class="dot">AV</div><div><b>Arjun Vankani</b><br><span>AI Engineer, OpinionAds</span></div></div>'
                f'<article>{p["html"]}</article>{CTA}{pn}</div>')
        (d / "index.html").write_text(page(p["title"] + " | Arjun Vankani", p["summary"], body,
                                           f'{SITE}/blog/{p["slug"]}/', 2), encoding="utf-8")

    from collections import Counter
    tc = Counter(t for p in posts for t in p["tags"])
    alltags = [t for t, c in sorted(tc.items(), key=lambda x: (-x[1], x[0])) if c >= 3][:14]
    items = "".join(
        f'<li data-tags="{html.escape("|".join(p["tags"]))}"><a href="{p["slug"]}/index.html"><time>{nice(p["date"])}</time>'
        f'<div><h2>{html.escape(p["title"])}</h2><p>{html.escape(p["summary"])}</p><div class="tg">'
        + "".join(f'<span>{html.escape(t)}</span>' for t in p["tags"]) + f'</div></div><span class="m">{p["minutes"]} min read</span></a></li>'
        for p in posts)
    filters = '<div class="filters" role="group" aria-label="Filter by topic"><button type="button" aria-pressed="true" data-t="">All</button>' + "".join(
        f'<button type="button" aria-pressed="false" data-t="{html.escape(t)}">{html.escape(t)}</button>' for t in alltags) + '</div>'
    js = """<script>document.querySelectorAll('.filters button').forEach(b=>b.addEventListener('click',()=>{
document.querySelectorAll('.filters button').forEach(x=>x.setAttribute('aria-pressed',x===b));const t=b.dataset.t;
document.querySelectorAll('.posts li').forEach(li=>{li.hidden=t&&!li.dataset.tags.split('|').includes(t)})}))</script>"""
    body = ('<section class="hero-b"><h1>Notes from shipping agents.</h1>'
            f'<p>What I learn building multi-agent systems, RAG, text-to-SQL and evals in production. A new post every morning. {len(posts)} so far.</p></section>'
            f'{filters}<ul class="posts">{items}</ul>{js}')
    (OUT / "index.html").write_text(page("Blog | Arjun Vankani", "Notes on agentic AI, RAG, evals and shipping LLM systems.",
                                         body, f"{SITE}/blog/", 1, "website"), encoding="utf-8")

    (OUT / "posts.json").write_text(json.dumps(
        [{k: p[k] for k in ("slug", "title", "date", "tags", "summary", "minutes")} for p in posts], indent=2), encoding="utf-8")

    def rfc822(d):
        return format_datetime(datetime.strptime(d, "%Y-%m-%d").replace(hour=4, tzinfo=timezone.utc))
    rss_items = "".join(
        f"<item><title>{html.escape(p['title'])}</title><link>{SITE}/blog/{p['slug']}/</link>"
        f"<guid>{SITE}/blog/{p['slug']}/</guid><pubDate>{rfc822(p['date'])}</pubDate>"
        f"<description>{html.escape(p['summary'])}</description></item>" for p in posts[:30])
    (ROOT / "feed.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
        f"<title>Arjun Vankani - Agentic AI notes</title><link>{SITE}/blog/</link>"
        f"<description>Agents, RAG, evals and shipping LLM systems.</description>{rss_items}</channel></rss>",
        encoding="utf-8")
    print(f"built {len(posts)} posts")


if __name__ == "__main__":
    main()
