#!/usr/bin/env python3
"""Build static site from posts/**/*.md into docs/."""
import re, html, pathlib, markdown

SRC = pathlib.Path("posts"); OUT = pathlib.Path("docs")
(OUT/"assets/img").mkdir(parents=True, exist_ok=True)

def render_md(md):
    md = re.sub(r'<callout[^>]*>', '\n<div class="callout">\n', md)
    md = md.replace('</callout>', '\n</div>\n')
    md = re.sub(r'<grid[^>]*>', '\n<div class="grid">\n', md)
    md = md.replace('</grid>', '\n</div>\n')
    md = re.sub(r'<column[^>]*>', '<div>', md)
    md = md.replace('</column>', '</div>')
    return md

posts = []
for p in sorted(SRC.rglob("*.md")):
    raw = p.read_text(encoding="utf-8")
    m = re.search(r'^#\s+(.+)$', raw, re.M)
    title = html.escape(m.group(1).strip()) if m else p.stem
    dm = re.search(r'发布于\s+(\d{4}-\d{2}-\d{2})', raw)
    date = dm.group(1) if dm else "2026-12-06"
    legacy = p.parent.name == "legacy"
    md = markdown.Markdown(extensions=["tables", "fenced_code"])
    body = md.convert(render_md(raw))
    excerpt = ""
    for line in raw.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and not line.startswith(">") and not line.startswith("<") and not line.startswith("-"):
            excerpt = html.escape(line[:120]); break
    posts.append({"slug": p.stem, "title": title, "date": date,
                  "legacy": legacy, "excerpt": excerpt, "body": body})

posts.sort(key=lambda x: x["date"], reverse=True)

tpl = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} · CodeCrafter Blog</title>
<link rel="stylesheet" href="{css}"></head><body>
<header class="site"><div class="wrap"><h1><a href="{root}index.html">CodeCrafter Blog</a></h1>
<nav><a href="{root}index.html">首页</a><a href="{root}about.html">关于</a></nav></div></header>
<main><div class="wrap">{content}</div></main>
<footer class="site"><div class="wrap">© 2026 CodeCrafter · Static blog on GitHub Pages</div></footer></body></html>"""

def card(x):
    tag = '<span class="tag legacy">旧文归档</span>' if x["legacy"] else '<span class="tag new">技术笔记</span>'
    return (f'<div class="card"><h2><a href="posts/{x["slug"]}.html">{x["title"]}</a></h2>'
            f'<div class="meta">{x["date"]} · {tag}</div><div class="excerpt">{x["excerpt"]}</div></div>')

recent = [x for x in posts if not x["legacy"]]
old = [x for x in posts if x["legacy"]]
sections = '<div class="post-list">' + "".join(card(x) for x in recent) + '</div>'
if old:
    sections += '<h2 class="section-title">旧文归档（2015）</h2><div class="post-list">' + "".join(card(x) for x in old) + '</div>'

(OUT/"index.html").write_text(tpl.format(title="CodeCrafter Blog", css="assets/css/style.css",
    root="./", content=sections), encoding="utf-8")
(OUT/"about.html").write_text(tpl.format(title="关于", css="assets/css/style.css", root="./",
    content='<article class="post"><h1>关于</h1><p>记录 Agent、大模型与工程实践方向的技术阅读笔记和论文解读，另归档 2015 年早期技术随笔。</p><p>作者：CodeCrafter（hellovigoss）</p></article>'), encoding="utf-8")
for x in posts:
    tag = '<span class="tag legacy">旧文归档</span>' if x["legacy"] else '<span class="tag new">技术笔记</span>'
    (OUT/"posts"/f'{x["slug"]}.html').write_text(tpl.format(title=x["title"],
        css="../assets/css/style.css", root="../",
        content=f'<article class="post"><h1>{x["title"]}</h1>'
        f'<div class="meta" style="color:#6b7280;font-size:13px;margin-bottom:18px">{x["date"]} · {tag}</div>{x["body"]}</article>'), encoding="utf-8")
(OUT/"assets/css/style.css").write_text(pathlib.Path("assets/css/style.css").read_text(encoding="utf-8"), encoding="utf-8")
print(f"built {len(posts)} post(s) -> docs/")
