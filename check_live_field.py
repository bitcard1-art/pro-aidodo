#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""라이브(https://pro.aidodo.kr/) 검증: HTTP 200 · 새 분야/카드 · 입점 자격 · 활동 유형 · 5개국어 · 데스크톱/모바일 스크린샷."""
import json, os, re

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "screenshots")
BASE = "https://pro.aidodo.kr/"

from playwright.sync_api import sync_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
report = {}

SCAN_JS = """
() => {
  const bad = [];
  const it = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null);
  let n;
  while ((n = it.nextNode())) {
    const p = n.parentNode;
    if (!p) continue;
    if (['SCRIPT','STYLE','NOSCRIPT','TEXTAREA'].includes(p.nodeName)) continue;
    if (/[\\uac00-\\ud7a3]/.test(n.nodeValue)) {
      const t = n.nodeValue.replace(/\\s+/g, ' ').trim();
      if (t) bad.push(t.slice(0, 80));
    }
  }
  document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(el => {
    ['placeholder','aria-label','title'].forEach(a => {
      const v = el.getAttribute(a);
      if (v && /[\\uac00-\\ud7a3]/.test(v)) bad.push(a + ': ' + v.slice(0, 50));
    });
  });
  return { n: bad.length, sample: bad.slice(0, 8) };
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)

    # 데스크톱
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    errs, bad = [], []
    pg.on("console", lambda m: errs.append(m.text[:160]) if m.type == "error" else None)
    pg.on("response", lambda r: bad.append((r.status, r.url[:110])) if r.status >= 400 else None)
    resp = pg.goto(BASE + "?lang=ko", wait_until="networkidle", timeout=45000)
    pg.wait_for_timeout(1200)
    d = {
        "status": resp.status,
        "title": pg.title(),
        "cards": pg.locator("#mktGrid .mkt-card").count(),
        "tabs": pg.locator(".cat-tab").count(),
        "who_cards": pg.locator("#who .who-card").count(),
        "apply_act": pg.locator("#proForm input[name='actType']").count(),
        "overflow": pg.evaluate("document.documentElement.scrollWidth - window.innerWidth"),
        "errors": errs[:3],
        "http_errors": bad[:3],
    }
    pg.screenshot(path=f"{OUT}/live-fs-01-desktop-hero-1440.png")
    pg.locator("#mktGrid").scroll_into_view_if_needed()
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/live-fs-02-desktop-market-1440.png")
    pg.locator("#who").scroll_into_view_if_needed()
    pg.wait_for_timeout(600)
    pg.screenshot(path=f"{OUT}/live-fs-03-desktop-who-1440.png")
    pg.locator("button[data-demo='field']").first.scroll_into_view_if_needed()
    pg.wait_for_timeout(400)
    pg.click("button[data-demo='field']")
    pg.wait_for_timeout(800)
    pg.screenshot(path=f"{OUT}/live-fs-04-desktop-demo-field-1440.png")
    pg.click("#demoClose")
    pg.wait_for_timeout(300)
    pg.goto(BASE + "?lang=ko#apply", wait_until="networkidle", timeout=45000)
    pg.wait_for_timeout(900)
    d["apply_act_live"] = pg.locator("#proForm input[name='actType']").count()
    pg.locator("#whoChoice").scroll_into_view_if_needed()
    pg.wait_for_timeout(400)
    pg.screenshot(path=f"{OUT}/live-fs-05-desktop-apply-activity-1440.png")
    d["act_labels"] = pg.eval_on_selector_all("#whoChoice .cl-t", "els => els.map(e => e.textContent.trim())")
    ctx.close()

    # 영어
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    pg.goto(BASE + "?lang=en", wait_until="networkidle", timeout=45000)
    pg.wait_for_timeout(1000)
    d["en_hangul"] = pg.evaluate(SCAN_JS)
    pg.locator("#who").scroll_into_view_if_needed()
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/live-fs-06-en-who-1440.png")
    ctx.close()

    # 모바일
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.goto(BASE + "?lang=ko", wait_until="networkidle", timeout=45000)
    pg.wait_for_timeout(1000)
    d["mobile_overflow"] = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    pg.screenshot(path=f"{OUT}/live-fs-07-mobile-hero-390.png")
    pg.locator(".mkt-section").scroll_into_view_if_needed()
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/live-fs-08-mobile-market-390.png")
    pg.click(".side-toggle")
    pg.wait_for_timeout(500)
    pg.screenshot(path=f"{OUT}/live-fs-09-mobile-drawer-390.png")
    pg.click(".side-nav a[data-nav='who']")
    pg.wait_for_timeout(900)
    pg.screenshot(path=f"{OUT}/live-fs-10-mobile-who-390.png")
    ctx.close()
    b.close()

print(json.dumps(d, ensure_ascii=False, indent=1))
