#!/usr/bin/env python3
"""
daily_post.py - draft one new blog post with an LLM and save it to posts/.

Rotates through the content pillars in scripts/topics.json (build log, trend
explainer, hot take, experiment, FDE playbook) and avoids repeating recent titles.

Needs ONE of these environment variables (set them as GitHub Actions secrets).
Checked in this order:
  GEMINI_API_KEY      model via BLOG_MODEL, default gemini-flash-latest
  ANTHROPIC_API_KEY   model via BLOG_MODEL, default claude-sonnet-5-5
  OPENAI_API_KEY      model via BLOG_MODEL, default gpt-5-mini
Optional:
  BLOG_DRAFT=true     write the post with draft: true (not published until you flip it)
"""
import json
import os
import re
import sys
import urllib.request
import urllib.error
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
CFG = json.loads((ROOT / "scripts" / "topics.json").read_text(encoding="utf-8"))


def recent_titles(n=40):
    titles = []
    for f in sorted(POSTS.glob("*.md"), reverse=True)[:n]:
        m = re.search(r'^title:\s*"?(.*?)"?\s*$', f.read_text(encoding="utf-8"), re.M)
        if m:
            titles.append(m.group(1))
    return titles


def build_prompt(pillar):
    avoid = "\n".join(f"- {t}" for t in recent_titles())
    return f"""You are ghost-writing a blog post for Arjun Vankani's engineering blog.

ABOUT ARJUN (only use facts from here about him):
{CFG['author_context']}

TODAY'S FORMAT: {pillar['name']}
{pillar['brief']}

RULES
- 600-900 words, first person, plain and confident, no hype words ("revolutionary", "game-changer", "delve").
- Practical: concrete engineering detail a hiring manager for an AI Agent / ML / Forward-Deployed Engineer role would respect.
- Never invent numbers, benchmark results, clients, colleagues or confidential details about his employer.
- Use ## subheadings and at most one fenced code block.
- Do not repeat or closely paraphrase any of these recent titles:
{avoid}

OUTPUT exactly this, nothing before or after:
---
title: "<catchy specific title, max 80 chars>"
date: {date.today().isoformat()}
tags: [<3 lowercase kebab-case tags>]
summary: "<one sentence hook, max 180 chars>"
---

<markdown body>
"""


def _post_json(url, body, headers, tries=4):
    """POST with retries: busy/overloaded servers (429, 5xx) are retried with backoff."""
    import time
    for attempt in range(tries):
        req = urllib.request.Request(url, data=body, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                wait = 20 * (attempt + 1)
                print(f"server busy (HTTP {e.code}); retrying in {wait}s")
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if attempt < tries - 1:
                time.sleep(15)
                continue
            raise


def call_gemini(prompt):
    models = [m for m in [os.environ.get("BLOG_MODEL"), "gemini-flash-latest", "gemini-2.5-flash", "gemini-flash-lite-latest"] if m]
    body = json.dumps({
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"maxOutputTokens": 4000},
    }).encode()
    last = None
    for model in dict.fromkeys(models):
        try:
            data = _post_json(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
                body, {"x-goog-api-key": os.environ["GEMINI_API_KEY"], "content-type": "application/json"})
            parts = data["candidates"][0]["content"]["parts"]
            print(f"written with {model}")
            return "".join(p.get("text", "") for p in parts if not p.get("thought"))
        except Exception as e:  # try the next model
            print(f"{model} failed: {e}")
            last = e
    raise last


def call_anthropic(prompt):
    body = json.dumps({
        "model": os.environ.get("BLOG_MODEL") or "claude-sonnet-5-5",
        "max_tokens": 3000,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
        "x-api-key": os.environ["ANTHROPIC_API_KEY"],
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=180) as r:
        data = json.load(r)
    return "".join(b.get("text", "") for b in data["content"])


def call_openai(prompt):
    body = json.dumps({
        "model": os.environ.get("BLOG_MODEL") or "gpt-5-mini",
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request("https://api.openai.com/v1/chat/completions", data=body, headers={
        "authorization": f"Bearer {os.environ['OPENAI_API_KEY']}",
        "content-type": "application/json",
    })
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)["choices"][0]["message"]["content"]


def main():
    from datetime import datetime, timedelta, timezone
    today = datetime.now(timezone(timedelta(hours=5, minutes=30))).date()  # IST
    if list(POSTS.glob(f"{today.isoformat()}-*.md")):
        print("a post for today already exists; nothing to do")
        return
    pillar = CFG["pillars"][today.toordinal() % len(CFG["pillars"])]
    prompt = build_prompt(pillar)

    if os.environ.get("GEMINI_API_KEY"):
        text = call_gemini(prompt)
    elif os.environ.get("ANTHROPIC_API_KEY"):
        text = call_anthropic(prompt)
    elif os.environ.get("OPENAI_API_KEY"):
        text = call_openai(prompt)
    else:
        sys.exit("Set GEMINI_API_KEY, ANTHROPIC_API_KEY or OPENAI_API_KEY as a repo secret")

    text = text.strip()
    text = re.sub(r"^```(?:markdown|md)?\s*\n(.*)\n```$", r"\1", text, flags=re.S).strip()
    m = re.search(r'^title:\s*"?(.*?)"?\s*$', text, re.M)
    if not text.startswith("---") or not m:
        sys.exit("model output did not contain valid front matter:\n" + text[:500])

    if os.environ.get("BLOG_DRAFT", "").lower() == "true":
        text = text.replace("\n---\n", "\ndraft: true\n---\n", 1)

    slug = re.sub(r"[^a-z0-9]+", "-", m.group(1).lower()).strip("-")[:60].rstrip("-")
    out = POSTS / f"{today.isoformat()}-{slug}.md"
    out.write_text(text + "\n", encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)} ({pillar['name']})")


if __name__ == "__main__":
    main()
