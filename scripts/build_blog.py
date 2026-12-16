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
        "minutes": max(1, round(words / 200)),
    }


CSS = """
:root{--bg:#0A0F14;--surface:#101823;--surface-2:#0D1420;--line:#1D2A38;--text:#E7EDF3;--muted:#8A9BAD;
--muted-2:#54677A;--teal:#2DD4BF;--amber:#F5B85C;--mono:'JetBrains Mono',monospace;--display:'Space Grotesk',sans-serif;--body:'Inter',sans-serif}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(900px 500px at 85% -10%,rgba(45,212,191,.08),transparent 60%),var(--bg);
color:var(--text);font-family:var(--body);line-height:1.7;-webkit-font-smoothing:antialiased}
a{color:var(--teal)}.wrap{max-width:760px;margin:0 auto;padding:0 24px}
header{border-bottom:1px solid var(--line);padding:18px 0;font-family:var(--mono);font-size:13px}
header .wrap{display:flex;justify-content:space-between;align-items:center}header a{text-decoration:none;color:var(--muted)}
header a.home{color:var(--teal)}h1{font-family:var(--display);font-size:clamp(1.9rem,4.5vw,2.6rem);line-height:1.15;margin:56px 0 12px}
.meta{font-family:var(--mono);font-size:12.5px;color:var(--muted-2);margin-bottom:36px}
.tag{font-family:var(--mono);font-size:11.5px;color:var(--muted);border:1px solid var(--line);padding:3px 8px;border-radius:5px;margin-right:6px}
article{font-size:17px;color:#cfd8e1}article h2{font-family:var(--display);color:var(--text);margin-top:42px;font-size:1.4rem}
article strong{color:var(--text)}article code{font-family:var(--mono);font-size:.88em;background:var(--surface);padding:2px 6px;border-radius:4px}
article pre{background:var(--surface-2);border:1px solid var(--line);border-radius:8px;padding:16px 18px;overflow-x:auto}
article pre code{background:none;padding:0}article blockquote{border-left:3px solid var(--teal);margin:0;padding-left:18px;color:var(--muted)}
.post-list{list-style:none;padding:0;margin:40px 0}.post-list li{border-bottom:1px solid var(--line);padding:22px 0}
.post-list a{font-family:var(--display);font-size:1.25rem;color:var(--text);text-decoration:none}.post-list a:hover{color:var(--teal)}
.post-list p{color:var(--muted);margin:6px 0 8px}footer{border-top:1px solid var(--line);margin-top:70px;padding:30px 0 50px;
font-family:var(--mono);font-size:12px;color:var(--muted-2)}.cta{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:20px 22px;margin-top:50px;color:var(--muted)}
"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?'
         'family=Space+Grotesk:wght@600;700&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">')


def page(title, desc, body, url, depth):
    up = "../" * depth
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><meta name="description" content="{html.escape(desc)}">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:type" content="article"><meta name="twitter:card" content="summary">
<link rel="alternate" type="application/rss+xml" title="Arjun Vankani - blog" href="{SITE}/feed.xml">
{FONTS}<style>{CSS}</style></head><body>
<header><div class="wrap"><a class="home" href="{up}index.html">&#9679; arjun.vankani</a>
<span><a href="{up}blog/index.html">blog</a> &nbsp; <a href="{up}feed.xml">rss</a> &nbsp; <a href="{up}index.html#contact">hire me</a></span></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">&copy; {datetime.now().year} {AUTHOR} &middot; Agentic AI Engineer &middot; <a href="{up}index.html">portfolio</a></div></footer>
</body></html>"""


def main():
    posts = [p for p in (parse(f) for f in sorted(POSTS.glob("*.md"))) if p]
    posts.sort(key=lambda p: p["date"], reverse=True)
    OUT.mkdir(exist_ok=True)

    for p in posts:
        d = OUT / p["slug"]
        d.mkdir(exist_ok=True)
        tags = "".join(f'<span class="tag">#{html.escape(t)}</span>' for t in p["tags"])
        body = (f'<h1>{html.escape(p["title"])}</h1><div class="meta">{p["date"]} &middot; {p["minutes"]} min read &nbsp; {tags}</div>'
                f'<article>{p["html"]}</article>'
                '<div class="cta">I\'m Arjun, an AI engineer building multi-agent systems, RAG and evals in production. '
                'Open to <strong>AI Agent / ML / Forward-Deployed Engineer</strong> roles. '
                '<a href="../../index.html#contact">Get in touch &rarr;</a></div>')
        (d / "index.html").write_text(page(p["title"] + " | Arjun Vankani", p["summary"], body,
                                           f'{SITE}/blog/{p["slug"]}/', 2), encoding="utf-8")

    items = "".join(
        f'<li><div class="meta" style="margin:0 0 4px">{p["date"]} &middot; {p["minutes"]} min</div>'
        f'<a href="{p["slug"]}/index.html">{html.escape(p["title"])}</a><p>{html.escape(p["summary"])}</p>'
        + "".join(f'<span class="tag">#{html.escape(t)}</span>' for t in p["tags"]) + "</li>"
        for p in posts)
    body = ('<h1>Writing</h1><div class="meta">notes from building agents in production &middot; '
            f'{len(posts)} posts &middot; <a href="../feed.xml">rss</a></div><ul class="post-list">{items}</ul>')
    (OUT / "index.html").write_text(page("Blog | Arjun Vankani", "Notes on agentic AI, RAG, evals and shipping LLM systems.",
                                         body, f"{SITE}/blog/", 1), encoding="utf-8")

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
