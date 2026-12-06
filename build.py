#!/usr/bin/env python3
"""Build static site from posts/**/*.md into docs/."""
import re, html, pathlib, markdown, shutil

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

# Inline SVG diagrams replace the four PNG figures (no binary upload channel on Pages).
SVG = {}

SVG["memory.png"] = '''<svg viewBox="0 0 720 240" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="read 分层挂载示意">
<rect x="40" y="36" width="300" height="110" rx="12" fill="#eef3ff" stroke="#3b5bdb" stroke-width="1.5"/>
<text x="190" y="74" text-anchor="middle" font-size="16" font-weight="600" fill="#1f2933">读者循环层</text>
<text x="190" y="108" text-anchor="middle" font-size="13" fill="#374151">保留读者任务状态</text>
<text x="190" y="130" text-anchor="middle" font-size="13" fill="#374151">外来页面被跳过</text>
<rect x="380" y="36" width="300" height="110" rx="12" fill="#f3f4f6" stroke="#94a3b8" stroke-width="1.5"/>
<text x="530" y="74" text-anchor="middle" font-size="16" font-weight="600" fill="#1f2933">读者注意力层</text>
<text x="530" y="108" text-anchor="middle" font-size="13" fill="#374151">挂载对方分支 KV 页面</text>
<text x="530" y="130" text-anchor="middle" font-size="13" fill="#374151">不占读者窗口、不写新页面</text>
<rect x="40" y="176" width="300" height="44" rx="10" fill="#fdecec"/>
<text x="190" y="203" text-anchor="middle" font-size="13" fill="#b42318">粘贴文本：偏离读者任务 57.9%</text>
<rect x="380" y="176" width="300" height="44" rx="10" fill="#e6f4ea"/>
<text x="530" y="203" text-anchor="middle" font-size="13" fill="#1a7f37">分层挂载：偏离 2.7% · 保留 92.2%</text>
</svg>'''

SVG["tree.png"] = '''<svg viewBox="0 0 720 250" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Octopus 分支树示意">
<rect x="300" y="20" width="120" height="44" rx="10" fill="#3b5bdb"/>
<text x="360" y="47" text-anchor="middle" font-size="14" fill="#fff">根线程</text>
<line x1="330" y1="64" x2="170" y2="116" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="6 4"/>
<line x1="360" y1="64" x2="360" y2="116" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="6 4"/>
<line x1="390" y1="64" x2="550" y2="116" stroke="#94a3b8" stroke-width="1.5" stroke-dasharray="6 4"/>
<rect x="100" y="116" width="140" height="44" rx="10" fill="#f3f4f6" stroke="#94a3b8"/>
<text x="170" y="143" text-anchor="middle" font-size="13" fill="#1f2933">分支 A</text>
<rect x="290" y="116" width="140" height="44" rx="10" fill="#f3f4f6" stroke="#94a3b8"/>
<text x="360" y="143" text-anchor="middle" font-size="13" fill="#1f2933">分支 B</text>
<rect x="480" y="116" width="140" height="44" rx="10" fill="#f3f4f6" stroke="#94a3b8"/>
<text x="550" y="143" text-anchor="middle" font-size="13" fill="#1f2933">分支 C</text>
<path d="M170 116 Q120 86 170 64" fill="none" stroke="#e05252" stroke-width="1.5" stroke-dasharray="5 4"/>
<text x="96" y="96" font-size="12" fill="#b42318">rewind 回退</text>
<line x1="240" y1="138" x2="480" y2="138" stroke="#f08c00" stroke-width="1.5" stroke-dasharray="5 4"/>
<text x="360" y="178" text-anchor="middle" font-size="12" fill="#b25e09">read 跨分支查阅</text>
<rect x="260" y="196" width="200" height="38" rx="10" fill="#eef3ff" stroke="#3b5bdb"/>
<text x="360" y="220" text-anchor="middle" font-size="13" fill="#1f2933">父分支汇总上报（done）</text>
</svg>'''

SVG["dag.png"] = '''<svg viewBox="0 0 720 180" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="DAG-GRPO 流程示意">
<rect x="20" y="60" width="150" height="60" rx="10" fill="#eef3ff" stroke="#3b5bdb"/>
<text x="95" y="86" text-anchor="middle" font-size="13" font-weight="600" fill="#1f2933">① 采样 G 棵树</text>
<text x="95" y="106" text-anchor="middle" font-size="12" fill="#6b7280">每题一组分支轨迹</text>
<line x1="170" y1="90" x2="205" y2="90" stroke="#94a3b8" stroke-width="1.5"/>
<rect x="205" y="60" width="150" height="60" rx="10" fill="#f3f4f6" stroke="#94a3b8"/>
<text x="280" y="86" text-anchor="middle" font-size="13" font-weight="600" fill="#1f2933">② 二元奖励</text>
<text x="280" y="106" text-anchor="middle" font-size="12" fill="#6b7280">R = 2y − 1</text>
<line x1="355" y1="90" x2="390" y2="90" stroke="#94a3b8" stroke-width="1.5"/>
<rect x="390" y="60" width="150" height="60" rx="10" fill="#f3f4f6" stroke="#94a3b8"/>
<text x="465" y="86" text-anchor="middle" font-size="13" font-weight="600" fill="#1f2933">③ 树级优势</text>
<text x="465" y="106" text-anchor="middle" font-size="12" fill="#6b7280">Leave-One-Out</text>
<line x1="540" y1="90" x2="575" y2="90" stroke="#94a3b8" stroke-width="1.5"/>
<rect x="575" y="60" width="125" height="60" rx="10" fill="#e6f4ea" stroke="#2f9e6e"/>
<text x="637" y="82" text-anchor="middle" font-size="12" font-weight="600" fill="#1f2933">④ 单次前反向</text>
<text x="637" y="102" text-anchor="middle" font-size="11" fill="#6b7280">共享前缀 · 梯度穿 read 边</text>
</svg>'''

_ablation = [("完整策略", 48.3, "#3b5bdb"), ("8 分支上限", 47.6, "#5c7ce6"),
             ("6 分支上限", 46.5, "#5c7ce6"), ("4 分支上限", 42.7, "#8aa2ee"),
             ("2 分支上限", 37.7, "#8aa2ee"), ("去 read", 46.3, "#f08c00"),
             ("去 rewind", 42.3, "#f08c00"), ("去 fork", 30.2, "#e05252")]
_rows = []
for i, (lab, val, col) in enumerate(_ablation):
    y = 24 + i * 28
    w = val / 50 * 380
    _rows.append(f'<text x="10" y="{y+16}" font-size="12" fill="#374151">{lab}</text>')
    _rows.append(f'<rect x="150" y="{y}" width="{w:.1f}" height="18" rx="5" fill="{col}"/>')
    _rows.append(f'<text x="{158+w:.1f}" y="{y+14}" font-size="12" fill="#1f2933">{val}%</text>')
SVG["ablation.png"] = '<svg viewBox="0 0 720 252" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="4B 策略消融柱状图">' + "".join(_rows) + "</svg>"

LEGACY_BASE = "https://raw.githubusercontent.com/hellovigoss/blog/main/img/"

# persist each SVG as a text file (binary PNGs have no upload channel through the MCP)
for _name, _svg in SVG.items():
    _stem = _name.rsplit(".", 1)[0]
    (OUT/"assets/img"/f"{_stem}.svg").write_text(_svg, encoding="utf-8")

def swap_images(body, legacy):
    def repl(m):
        alt = re.search(r'alt="([^"]*)"', m.group(0))
        alt = alt.group(1) if alt else ""
        src = m.group(1)
        name = src.rsplit("/", 1)[-1]
        if legacy:
            return f'<img src="{LEGACY_BASE}{src.split("legacy/")[1]}" alt="{alt}"/>'
        if name in SVG:
            stem = name.rsplit(".", 1)[0]
            return (f'<figure class="diagram"><img class="diagram-svg" '
                    f'src="../assets/img/{stem}.svg" alt="{alt}"/>'
                    f'<figcaption>{alt}</figcaption></figure>')
        return m.group(0)
    return re.sub(r'<img[^>]*src="([^"]+)"[^>]*/?>', repl, body)

for p in sorted(SRC.rglob("*.md")):
    raw = p.read_text(encoding="utf-8")
    m = re.search(r'^#\s+(.+)$', raw, re.M)
    title = html.escape(m.group(1).strip()) if m else p.stem
    body_raw = re.sub(r'^#\s+.+\n', '', raw, count=1, flags=re.M)
    dm = re.search(r'发布于\s+(\d{4}-\d{2}-\d{2})', raw)
    date = dm.group(1) if dm else "2026-12-06"
    legacy = p.parent.name == "legacy"
    md = markdown.Markdown(extensions=["tables", "fenced_code"])
    body = md.convert(render_md(body_raw))
    body = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', body)
    body = swap_images(body, legacy)
    body = body.replace('<p><figure', '<figure').replace('</figure></p>', '</figure>')
    excerpt = ""
    for line in raw.splitlines():
        line = line.strip()
        if line and not line.startswith("#") and not line.startswith(">") and not line.startswith("<") and not line.startswith("-"):
            line = re.sub(r'\*\*([^*]+)\*\*', r'\1', line)
            excerpt = html.escape(line[:120]); break
    posts.append({"slug": p.stem, "title": title, "date": date,
                  "legacy": legacy, "excerpt": excerpt, "body": body})

posts.sort(key=lambda x: x["date"], reverse=True)

tpl = """<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title>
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

(OUT/"index.html").write_text(tpl.format(title="CodeCrafter Blog", css="assets/css/style.css", root="./",
    content=sections), encoding="utf-8")
(OUT/"about.html").write_text(tpl.format(title="关于", css="assets/css/style.css", root="./",
    content='<article class="post"><h1>关于</h1><p>记录 Agent、大模型与工程实践方向的技术阅读笔记和论文解读，另归档 2015 年早期技术随笔。</p><p>作者：CodeCrafter（hellovigoss）</p></article>'), encoding="utf-8")
for x in posts:
    tag = '<span class="tag legacy">旧文归档</span>' if x["legacy"] else '<span class="tag new">技术笔记</span>'
    (OUT/"posts"/f'{x["slug"]}.html').write_text(tpl.format(title=x["title"],
        css="../assets/css/style.css", root="../",
        content=f'<article class="post"><h1>{x["title"]}</h1>'
        f'<div class="meta" style="color:#6b7280;font-size:13px;margin-bottom:18px">{x["date"]} · {tag}</div>{x["body"]}</article>'), encoding="utf-8")
src_img = pathlib.Path("assets/img")
if src_img.exists():
    for f in src_img.rglob("*"):
        if f.is_file():
            rel = f.relative_to(src_img)
            target = OUT/"assets/img"/rel
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, target)
(OUT/"assets/css/style.css").write_text(pathlib.Path("assets/css/style.css").read_text(encoding="utf-8"), encoding="utf-8")
print(f"built {len(posts)} post(s) -> docs/")
