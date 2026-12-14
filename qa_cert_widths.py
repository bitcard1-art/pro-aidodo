#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""라이브 가로 폭 점검 — 320/360/390/430 #who CTA·#preview 첨부 UI 넘침 여부."""
import json, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ROOT, "screenshots")
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
R = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    for w in (320, 360, 390, 430):
        ctx = b.new_context(viewport={"width": w, "height": 800}, is_mobile=True, has_touch=True, locale="ko-KR")
        pg = ctx.new_page()
        pg.goto("https://pro.aidodo.kr/index.html?lang=ko#who", wait_until="domcontentloaded"); pg.wait_for_timeout(1600)
        R[w] = pg.evaluate("""() => {
          const cta = document.querySelector('.who-cta');
          const btns = [...cta.querySelectorAll('.btn')].map(b => Math.round(b.getBoundingClientRect().width));
          return {doc: document.documentElement.scrollWidth, win: innerWidth, cta: Math.round(cta.getBoundingClientRect().width), btns};
        }""")
        pg.goto("https://pro.aidodo.kr/index.html?lang=ko&x=1#preview", wait_until="domcontentloaded"); pg.wait_for_timeout(1600)
        R[str(w) + "p"] = pg.evaluate("""() => {
          const f = document.getElementById('twinCertField');
          const r = f.getBoundingClientRect();
          return {doc: document.documentElement.scrollWidth, win: innerWidth, field: Math.round(r.width), left: Math.round(r.left)};
        }""")
        if w == 320:
            pg.eval_on_selector("#twinCertField", "el => el.scrollIntoView({block:'center'})"); pg.wait_for_timeout(400)
            pg.screenshot(path=os.path.join(OUT, "live-cert-preview-ko-320.png"))
        ctx.close()
    b.close()
print(json.dumps(R, ensure_ascii=False, indent=2))
