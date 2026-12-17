#!/usr/bin/env python3
"""Edit blog posts from the command line.

Run from the repository folder:  python scripts/post.py <command> ...

  list [WORD]                       list posts (optionally only those containing WORD)
  show SLUG                         print a post's fields and first lines
  set SLUG FIELD VALUE              change one field of one post
                                    FIELD: title | date | summary | tags | draft
                                    tags as "a, b, c"; draft as true/false; date as YYYY-MM-DD
  add-tag  TAG  SLUG [SLUG ...]     add a tag to posts   (use ALL for every post)
  rm-tag   TAG  SLUG [SLUG ...]     remove a tag from posts (ALL works too)
  hide SLUG [SLUG ...]              hide posts (draft: true)
  show-post SLUG [SLUG ...]         un-hide posts
  replace "OLD" "NEW" SLUG [...]    find and replace in title, summary and text (ALL works)
  new "Title" [YYYY-MM-DD]          create a new post file and print its path
  build                             rebuild the blog locally (blog/ and feed.xml)

SLUG is the post's web address, e.g. cnns-explained (from .../blog/cnns-explained/).
Nothing is published until you commit and push.
"""
import re
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
FIELDS = ("title", "date", "summary", "tags", "draft")


def files():
    return sorted(POSTS.glob("*.md"))


def slug_of(p):
    return re.sub(r"^\d{4}-\d{2}-\d{2}-", "", p.stem)


def find(slug):
    hits = [p for p in files() if slug_of(p) == slug or p.stem == slug or p.name == slug]
    if not hits:
        sys.exit(f"No post called '{slug}'. Run: python scripts/post.py list")
    return hits[0]


def targets(args):
    return files() if args == ["ALL"] else [find(s) for s in args]


def read(p):
    text = p.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    meta = {"title": "", "date": "", "tags": [], "summary": "", "draft": False}
    body = text
    if m:
        body = m.group(2).lstrip("\n")
        for line in m.group(1).splitlines():
            if ":" not in line:
                continue
            k, v = line.split(":", 1)
            k, v = k.strip(), v.strip()
            if k == "tags":
                meta["tags"] = [t.strip().strip("\"'") for t in v.strip("[]").split(",") if t.strip()]
            elif k == "draft":
                meta["draft"] = v.lower() == "true"
            else:
                if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                    v = v[1:-1]
                meta[k] = v
    return meta, body


def q(s):
    return '"' + str(s).replace('"', "\u201d") + '"'


def write(p, meta, body):
    fm = (f"---\ntitle: {q(meta['title'])}\ndate: {meta['date']}\ntags: [{', '.join(meta['tags'])}]\n"
          f"summary: {q(meta['summary'])}\n" + ("draft: true\n" if meta["draft"] else "") + "---\n\n")
    p.write_text(fm + body.strip() + "\n", encoding="utf-8")


def tagify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def main(a):
    if not a or a[0] in ("-h", "--help", "help"):
        print(__doc__)
        return
    cmd, rest = a[0], a[1:]

    if cmd == "list":
        word = rest[0].lower() if rest else ""
        for p in sorted(files(), key=lambda p: read(p)[0]["date"], reverse=True):
            m, body = read(p)
            if word and word not in (m["title"] + " " + " ".join(m["tags"]) + " " + body).lower():
                continue
            print(f"{m['date']}  {'[hidden] ' if m['draft'] else ''}{slug_of(p)}\n            {m['title']}")
    elif cmd == "show":
        p = find(rest[0]); m, body = read(p)
        print(f"file:    {p.relative_to(ROOT)}")
        for k in FIELDS:
            print(f"{k + ':':9}{', '.join(m[k]) if k == 'tags' else m[k]}")
        print("\n" + "\n".join(body.splitlines()[:12]) + "\n...")
    elif cmd == "set":
        if len(rest) < 3 or rest[1] not in FIELDS:
            sys.exit("Usage: set SLUG FIELD VALUE   (FIELD: title | date | summary | tags | draft)")
        p = find(rest[0]); m, body = read(p); field, value = rest[1], " ".join(rest[2:])
        if field == "tags":
            m["tags"] = [tagify(t) for t in value.split(",") if t.strip()]
        elif field == "draft":
            m["draft"] = value.lower() in ("true", "yes", "1")
        elif field == "date":
            datetime.strptime(value, "%Y-%m-%d")  # validates the format
            m["date"] = value
        else:
            m[field] = value
        write(p, m, body)
        print(f"{slug_of(p)}: {field} updated")
    elif cmd in ("add-tag", "rm-tag"):
        tag = tagify(rest[0])
        for p in targets(rest[1:]):
            m, body = read(p)
            m["tags"] = [t for t in m["tags"] if t != tag] + ([tag] if cmd == "add-tag" else [])
            write(p, m, body)
        print(f"{cmd} '{tag}' done")
    elif cmd in ("hide", "show-post"):
        for p in targets(rest):
            m, body = read(p); m["draft"] = cmd == "hide"; write(p, m, body)
        print(f"{cmd} done for {len(rest) if rest != ['ALL'] else 'all'} post(s)")
    elif cmd == "replace":
        old, new, slugs = rest[0], rest[1], rest[2:]
        n = 0
        for p in targets(slugs):
            m, body = read(p)
            before = (m["title"], m["summary"], body)
            m["title"], m["summary"], body = (s.replace(old, new) for s in before)
            if (m["title"], m["summary"], body) != before:
                write(p, m, body); n += 1
        print(f"replaced in {n} post(s)")
    elif cmd == "new":
        title = rest[0]
        day = rest[1] if len(rest) > 1 else datetime.now(timezone(timedelta(hours=5, minutes=30))).date().isoformat()
        slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")[:70]
        p = POSTS / f"{day}-{slug}.md"
        if p.exists():
            sys.exit(f"{p.name} already exists")
        write(p, {"title": title, "date": day, "tags": [], "summary": "", "draft": True}, "## First heading\n\nStart writing here.")
        print(f"created {p.relative_to(ROOT)} (hidden until you set draft false)")
    elif cmd == "build":
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_blog.py")], check=True)
    else:
        sys.exit(f"Unknown command '{cmd}'. Run: python scripts/post.py help")


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    main(sys.argv[1:])
