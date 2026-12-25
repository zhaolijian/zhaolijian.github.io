#!/usr/bin/env python3
"""AI 产品作品集 —— 静态站点构建脚本

用法：
    python3 build.py            # 构建到 _site/
    python3 build.py --serve    # 构建后本地预览 http://127.0.0.1:8777

站点展示两个独立项目案例：源引 GEO 与 Personal Agent。
- src/base.html        页面骨架（head / header / footer）
- src/pages/           首页与案例页（静态 HTML 片段）
- assets/              样式、脚本、图片
- 构建产物输出到 _site/，由 GitHub Actions 发布到 GitHub Pages
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import http.server
import pathlib
import shutil
import socketserver

ROOT = pathlib.Path(__file__).resolve().parent
SRC = ROOT / "src"
PAGES_DIR = SRC / "pages"
PUB = ROOT / "_site"
ASSETS = ROOT / "assets"

SITE_URL = "https://zhaolijian.github.io"
SITE_NAME = "AI 产品作品集"
YEAR = dt.date.today().year

NAV = [
    ("geo", "/cases/geo.html", "GEO"),
    ("personal-agent", "/cases/personal-agent.html", "Personal Agent"),
]

PAGE_DEFAULTS = {
    "brand_tag": "GEO",
    "site_description": "一个独立完成的 AI 产品案例：源引 GEO。",
    "footer_tagline": "一个独立完成的 AI 产品案例：源引 GEO。<br>写清问题、取舍、证据与边界。",
    "footer_projects": '          <li><a href="/cases/geo.html">源引 GEO</a></li>',
    "footer_copyright": "源引 GEO 项目案例",
}

PAGES = [
    dict(
        out="index.html",
        nav="home",
        title=f"{SITE_NAME}｜源引 GEO",
        desc="源引 GEO：面向中小企业的生成式引擎优化产品。记录从诊断、策略、文章 Agent 到 Web + App 回测的产品设计、关键取舍、评测证据与边界。",
    ),
    dict(
        out="cases/geo.html",
        nav="geo",
        title="源引 GEO：让品牌在 AI 答案里「可被引用」｜AI 产品作品集",
        desc="源引 GEO：面向中小企业的生成式引擎优化产品——诊断 → 策略 → 执行 → 回测四段闭环，四层诊断、文章 Agent 与 Web + App 模拟器实测。",
    ),
    dict(
        out="cases/personal-agent.html",
        nav="personal-agent",
        title="Personal Agent：把个人助手做成下一个入口｜AI 产品作品集",
        desc="Personal Agent：从第一性原理出发的本地优先个人 Agent。语音优先、插件化能力、本地记忆，以及用 DeepSeek Harness 与规范驱动开发把产品做出来的全过程。",
        brand_tag="Personal Agent",
        site_description="两个独立完成的 AI 产品案例：源引 GEO 与 Personal Agent。",
        footer_tagline="两个独立完成的 AI 产品案例：源引 GEO、Personal Agent。<br>写清问题、取舍、证据与边界。",
        footer_projects='          <li><a href="/cases/geo.html">源引 GEO</a></li>\n          <li><a href="/cases/personal-agent.html">Personal Agent</a></li>',
        footer_copyright="Personal Agent 项目案例",
    ),
]

# 旧案例地址已下线；保留静态跳转，避免历史链接直接 404。
REDIRECTS = {
    "cases/yueji.html": "/cases/geo.html",
}

NOT_FOUND = """<section class="section closing">
  <div class="wrap">
    <p class="eyebrow">404</p>
    <h1>页面走丢了</h1>
    <p>这个地址没有对应内容。站点目前收录源引 GEO 与 Personal Agent 两个项目案例，可以从首页继续浏览。</p>
    <div class="closing-actions">
      <a class="btn btn-primary" href="/">回到作品集</a>
      <a class="btn btn-ghost" href="/cases/geo.html">源引 GEO</a>
      <a class="btn btn-ghost" href="/cases/personal-agent.html">Personal Agent</a>
    </div>
  </div>
</section>"""


def nav_html(active: str) -> str:
    items = []
    for key, href, label in NAV:
        current = ' aria-current="page"' if key == active else ""
        items.append(f'      <a href="{href}"{current}>{label}</a>')
    return "\n".join(items)


def fill(tpl: str, mapping: dict) -> str:
    for key, value in mapping.items():
        tpl = tpl.replace("{{" + key + "}}", value)
        tpl = tpl.replace("<!--" + key + "-->", value)
    return tpl


def write_redirect(out: str, target: str) -> None:
    """为已下线案例写一个不进入 sitemap 的静态跳转页。"""
    dest = PUB / out
    dest.parent.mkdir(parents=True, exist_ok=True)
    html = (
        "<!doctype html>\n"
        '<html lang="zh-CN">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="robots" content="noindex">\n'
        f'<meta http-equiv="refresh" content="0; url={target}">\n'
        f'<link rel="canonical" href="{SITE_URL}{target}">\n'
        f"<title>页面已迁移｜{SITE_NAME}</title>\n"
        "</head>\n<body>\n"
        f'<p>该案例已不再展示，正在前往 <a href="{target}">源引 GEO 案例</a>。</p>\n'
        "</body>\n</html>\n"
    )
    dest.write_text(html, encoding="utf-8")
    print(f"[redirect] {out} → {target}")


def build() -> None:
    if PUB.exists():
        shutil.rmtree(PUB)
    PUB.mkdir(parents=True, exist_ok=True)

    shutil.copytree(ASSETS, PUB / "assets", dirs_exist_ok=True)
    (PUB / ".nojekyll").write_text("", encoding="utf-8")

    base = (SRC / "base.html").read_text(encoding="utf-8")
    css_version = hashlib.sha256((ASSETS / "css" / "style.css").read_bytes()).hexdigest()[:10]

    def write_page(out: str, nav: str, title: str, desc: str, body: str, **options) -> None:
        dest = PUB / out
        dest.parent.mkdir(parents=True, exist_ok=True)
        canonical = f"{SITE_URL}/" if out == "index.html" else f"{SITE_URL}/{out}"
        meta = dict(PAGE_DEFAULTS)
        meta.update(options)
        html = fill(base, dict(
            title=title,
            og_title=title,
            description=desc,
            canonical=canonical,
            nav=nav_html(nav),
            content=body,
            css_version=css_version,
            year=str(YEAR),
            **meta,
        ))
        dest.write_text(html, encoding="utf-8")
        print(f"[ok] {out}")

    # ---- 首页与案例页（静态 HTML）----
    for page in PAGES:
        out = page["out"]
        src = PAGES_DIR / out
        body = src.read_text(encoding="utf-8") if src.exists() else ""
        page_meta = {key: page[key] for key in PAGE_DEFAULTS if key in page}
        write_page(out, page["nav"], page["title"], page["desc"], body, **page_meta)

    # ---- 旧案例跳转 ----
    for out, target in REDIRECTS.items():
        write_redirect(out, target)

    # ---- 404 ----
    write_page("404.html", "", f"页面不存在｜{SITE_NAME}", "页面不存在", NOT_FOUND)

    # ---- sitemap / robots ----
    urls = ["", "cases/geo.html", "cases/personal-agent.html"]
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for out in urls:
        loc = f"{SITE_URL}/" if out == "" else f"{SITE_URL}/{out}"
        priority = "1.0" if out == "" else "0.8"
        lines.append(f"  <url><loc>{loc}</loc><priority>{priority}</priority></url>")
    lines.append("</urlset>")
    (PUB / "sitemap.xml").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (PUB / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n", encoding="utf-8")

    print(f"\n构建完成 → {PUB}")
    print("页面数：首页 1 + 案例 2 + 404 1（另含旧案例跳转 1）")


def serve(port: int = 8777) -> None:
    handler = lambda *a, **kw: http.server.SimpleHTTPRequestHandler(*a, directory=str(PUB), **kw)
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", port), handler) as httpd:
        print(f"预览：http://127.0.0.1:{port}/  （Ctrl+C 停止）")
        httpd.serve_forever()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--serve", action="store_true")
    ap.add_argument("--port", type=int, default=8777)
    args = ap.parse_args()
    build()
    if args.serve:
        serve(args.port)
