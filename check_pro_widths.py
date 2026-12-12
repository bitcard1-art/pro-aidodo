#!/usr/bin/env python3
"""헤더 폭 스윕 — 768~1440에서 언어·내 계정 버튼이 겹치거나 넘치지 않는지."""
import json
from playwright.sync_api import sync_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
URL = "http://127.0.0.1:8124/?lang=ko"
out = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    for w in [1440, 1280, 1024, 900, 820, 768, 720, 700, 660, 640, 600, 480, 390, 360]:
        ctx = b.new_context(viewport={"width": w, "height": 800})
        page = ctx.new_page()
        page.goto(URL, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(500)
        d = page.evaluate(
            """() => {
              const box = s => { const e = document.querySelector(s); if (!e) return null;
                const r = e.getBoundingClientRect(); const st = getComputedStyle(e);
                return {x: Math.round(r.x), w: Math.round(r.width), right: Math.round(r.right), vis: st.display !== 'none' && r.width > 0}; };
              const lang = document.querySelector('.lang-switch')?.getBoundingClientRect().width ? '.lang-switch' : '.lang-select';
              return {
                lang: box(lang), acc: box('header a.nav-account'), brand: box('header .brand'),
                inner: Math.round(document.querySelector('.nav-inner').getBoundingClientRect().right),
                overflow: document.documentElement.scrollWidth - window.innerWidth,
                acc_label: getComputedStyle(document.querySelector('header a.nav-account .lbl')).display
              };
            }"""
        )
        overlap = False
        if d["lang"] and d["acc"] and d["lang"]["vis"] and d["acc"]["vis"]:
            overlap = d["lang"]["right"] > d["acc"]["x"] + 0.5
        d["overlap"] = overlap
        out[w] = d
        if w in (1024, 700, 640, 390):
            page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/width-{w}-header.png",
                            clip={"x": 0, "y": 0, "width": w, "height": 90})
        ctx.close()
    b.close()
print(json.dumps(out, ensure_ascii=False, indent=1))
