#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""라이브 390px — #preview 자격증·증명서 UI 깨끗한 스크린샷(도리 창 닫힌 상태). 실제 접수 없음."""
import json, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ROOT, "screenshots")
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
R = {}
big = os.path.join(ROOT, "live_probe_photo.jpg")
if not os.path.exists(big):
    from PIL import Image
    img = Image.new("RGB", (3000, 2200)); px = img.load()
    for y in range(0, 2200, 4):
        for x in range(0, 3000, 4):
            c = ((x * 7 + y * 13) % 256, (x * 3) % 256, (y * 5) % 256)
            for dy in range(4):
                for dx in range(4):
                    px[x + dx, y + dy] = c
    img.save(big, "JPEG", quality=95)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    errs = []
    pg.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
    pg.goto("https://pro.aidodo.kr/index.html?lang=ko#preview", wait_until="domcontentloaded")
    pg.wait_for_timeout(2200)
    R["dori_open_at_start"] = pg.evaluate("""() => { const h=document.querySelector('[data-aidodo-cs]'); const sr=h&&h.shadowRoot; const pan=sr&&sr.querySelector('.panel'); return !!(pan && pan.classList.contains('open')); }""")
    pg.set_input_files("#twinCertFile", big); pg.wait_for_timeout(3200)
    R["chips"] = pg.eval_on_selector_all("#twinCertList .cert-chip", "e => e.map(x => x.innerText.replace(/\\n/g,' | '))")
    pg.eval_on_selector("#twinCertField", "el => el.scrollIntoView({block:'center'})"); pg.wait_for_timeout(700)
    pg.screenshot(path=os.path.join(OUT, "live-cert-preview-ko-clean-390.png"))
    # 사업자 선택 시 필수 안내 확인(전송 직전 차단) — 실제 접수 없음
    pg.check("input[name='twinWho'][value='biz']")
    pg.fill("#twinName", "QA 도배 기술자")
    pg.fill("#twinKnow", "현장 사진 6장이면 견적표를 만듭니다. 12년 경력.")
    pg.fill("#twinPrice", "30000")
    pg.check("#twinAgree")
    posted = {"n": 0}
    def guard(route):
        posted["n"] += 1
        route.abort()
    pg.route("**/v1/pro/experts/apply", guard)
    pg.eval_on_selector("#twinCertList .cert-del", "el => el.click()"); pg.wait_for_timeout(400)
    pg.eval_on_selector("#twinApply", "el => { el.scrollIntoView({block:'center'}); el.click(); }"); pg.wait_for_timeout(900)
    R["biz_block_msg"] = pg.inner_text("#twinApplyMsg").strip()[:100]
    R["posted"] = posted["n"]
    pg.screenshot(path=os.path.join(OUT, "live-cert-biz-required-390.png"))
    R["console"] = [e for e in errs if "favicon" not in e][:6]
    ctx.close(); b.close()
try:
    os.remove(big)
except OSError:
    pass
print(json.dumps(R, ensure_ascii=False, indent=2))
