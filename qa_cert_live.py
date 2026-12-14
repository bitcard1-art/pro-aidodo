#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""라이브(pro.aidodo.kr) 검증 — 입점 자격 버튼 · 자격증/증명서 첨부 (390px, 한국어). 실제 접수는 하지 않는다."""
import json, os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
BASE = "https://pro.aidodo.kr/"
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
R = {}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))

    pg.goto(BASE + "?lang=ko#who", wait_until="domcontentloaded")
    pg.wait_for_timeout(2500)
    R["who_mailto"] = pg.eval_on_selector_all("#view-who a[href^='mailto:']", "e => e.length")
    R["who_apply_label"] = pg.inner_text("#whoApplyBtn").strip()
    R["who_ask_label"] = pg.inner_text("#whoAskBtn").strip()
    R["who_note"] = pg.inner_text("#whoAskNote").strip()[:80]
    pg.eval_on_selector(".who-cta", "el => el.scrollIntoView({block:'center'})"); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, "live-cert-who-390.png"))

    pg.click("#whoApplyBtn"); pg.wait_for_timeout(900)
    R["hash_after_apply"] = pg.evaluate("location.hash")
    R["preview_visible"] = pg.evaluate("!document.getElementById('view-preview').hidden")

    # 도리 상담 창
    pg.goto(BASE + "?lang=ko#who", wait_until="domcontentloaded"); pg.wait_for_timeout(3000)
    pg.eval_on_selector("#whoAskBtn", "el => el.click()"); pg.wait_for_timeout(1500)
    R["dori"] = pg.evaluate("""() => {
      const h = document.querySelector('[data-aidodo-cs]'); const sr = h && h.shadowRoot;
      const pan = sr && sr.querySelector('.panel');
      if (!pan) return null;
      const r = pan.getBoundingClientRect();
      return {open: pan.classList.contains('open'), w: Math.round(r.width), h: Math.round(r.height)};
    }""")
    pg.screenshot(path=os.path.join(OUT, "live-cert-who-dori-390.png"))

    # 신청 폼 — 첨부 UI (실제 접수 없음)
    pg.goto(BASE + "?lang=ko#preview", wait_until="domcontentloaded"); pg.wait_for_timeout(2000)
    R["cert_ui"] = pg.evaluate("({info: !!document.getElementById('twinCertInfo'), file: !!document.getElementById('twinCertFile'), hint: (document.getElementById('twinCertHint')||{}).textContent ? document.getElementById('twinCertHint').textContent.slice(0,40) : ''})")
    big = os.path.join(ROOT, "live_probe_photo.jpg")
    if not os.path.exists(big):
        from PIL import Image
        img = Image.new("RGB", (3000, 2200))
        px = img.load()
        for y in range(0, 2200, 4):
            for x in range(0, 3000, 4):
                c = ((x * 7 + y * 13) % 256, (x * 3) % 256, (y * 5) % 256)
                for dy in range(4):
                    for dx in range(4):
                        px[x + dx, y + dy] = c
        img.save(big, "JPEG", quality=95)
    R["probe_photo_bytes"] = os.path.getsize(big)
    pg.set_input_files("#twinCertFile", big); pg.wait_for_timeout(3000)
    R["chips"] = pg.eval_on_selector_all("#twinCertList .cert-chip", "els => els.map(e => e.innerText.replace(/\\n/g,' | '))")
    R["files"] = pg.evaluate("(window.AIDODO_TWIN_CERT ? window.AIDODO_TWIN_CERT.files() : []).map(f => ({t:f.type,s:f.size}))")
    pg.eval_on_selector("#twinCertField", "el => el.scrollIntoView({block:'center'})"); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT, "live-cert-preview-390.png"))
    R["overflow"] = pg.evaluate("({doc: document.documentElement.scrollWidth, win: window.innerWidth})")
    R["console"] = [e for e in errs if "favicon" not in e][:8]
    ctx.close(); b.close()
    try:
        os.remove(big)
    except OSError:
        pass

print(json.dumps(R, ensure_ascii=False, indent=2))
