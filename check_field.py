#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""무사업자·생활시공 확장 검증: 새 분야·카드·데모·입점 자격·활동 유형·5개국어·반응형."""
import http.server, json, os, re, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
os.makedirs(OUT, exist_ok=True)
PORT = 8807


class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass


socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Quiet)
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.4)
BASE = f"http://127.0.0.1:{PORT}/"

from playwright.sync_api import sync_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
HANGUL = re.compile(r"[\uac00-\ud7a3]")
report = {}

SCAN_JS = """
() => {
  const bad = [];
  const walk = (root) => {
    const it = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let n;
    while ((n = it.nextNode())) {
      const p = n.parentNode;
      if (!p) continue;
      const tag = p.nodeName;
      if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT' || tag === 'TEXTAREA') continue;
      if (/[\\uac00-\\ud7a3]/.test(n.nodeValue)) {
        const t = n.nodeValue.replace(/\\s+/g, ' ').trim();
        if (t) bad.push(t.slice(0, 90));
      }
    }
    document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(el => {
      ['placeholder','aria-label','title'].forEach(a => {
        const v = el.getAttribute(a);
        if (v && /[\\uac00-\\ud7a3]/.test(v)) bad.push(a + ': ' + v.slice(0, 60));
      });
    });
  };
  walk(document.body);
  return { n: bad.length, sample: bad.slice(0, 10) };
}
"""

OVF_JS = """() => {
  const de = document.documentElement;
  const wide = [];
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > de.clientWidth + 2 || r.left < -2)) {
      let a = el;
      while (a && a !== document.body) {
        const cs = getComputedStyle(a);
        if (cs.position === 'fixed' || a.hasAttribute('hidden') || cs.overflowX === 'auto' ||
            cs.overflowX === 'scroll' || a.classList.contains('side-scrim')) return;
        a = a.parentElement;
      }
      wide.push(el.tagName.toLowerCase() + '.' + (el.className || '').toString().split(' ')[0]);
    }
  });
  return { scrollW: de.scrollWidth, clientW: de.clientWidth, wide: wide.slice(0, 6) };
}"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)

    # ---------------- 데스크톱 · 한국어 ----------------
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    errs, bad = [], []
    page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
    page.on("response", lambda r: bad.append((r.status, r.url[:120])) if r.status >= 400 else None)
    resp = page.goto(BASE + "?lang=ko", wait_until="networkidle", timeout=40000)
    d = {"status": resp.status, "title": page.title()}
    d["cards"] = page.locator("#mktGrid .mkt-card").count()
    d["tabs"] = page.locator(".cat-tab").count()
    d["tab_labels"] = page.eval_on_selector_all(".cat-tab", "els => els.map(e => e.textContent.trim())")
    d["count_text"] = page.inner_text("#mktCount")
    d["overflow"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    d["who_section"] = page.locator("#who").is_visible()
    d["who_cards"] = page.locator("#who .who-card").count()
    d["badge_personal"] = page.locator("#mktGrid .mc-badges .is-personal").count()
    d["badge_biz"] = page.locator("#mktGrid .mc-badges .is-biz").count()
    d["badge_license"] = page.locator("#mktGrid .mc-badges .is-license").count()
    d["apply_act_radios"] = page.locator("#proForm input[name='actType']").count()
    d["twin_act_radios"] = page.locator("#twinForm input[name='twinWho']").count()
    d["drawer_items"] = page.eval_on_selector_all(".side-nav .sl-t", "els => els.map(e => e.textContent.trim())")
    page.screenshot(path=f"{OUT}/fs-01-desktop-hero-1440.png")
    page.screenshot(path=f"{OUT}/fs-02-desktop-market-full-1440.png", full_page=True)

    # 새 분야 필터
    page.click(".cat-tab[data-cat='field']")
    page.wait_for_timeout(250)
    d["tab_field"] = page.evaluate("[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).length")
    page.locator("#mktGrid .mkt-card:not([hidden])").first.screenshot(path=f"{OUT}/fs-03-desktop-card-field-1440.png")
    page.click(".cat-tab[data-cat='creative']")
    page.wait_for_timeout(200)
    d["tab_creative"] = page.evaluate("[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).length")
    page.click(".cat-tab[data-cat='labor']")
    page.wait_for_timeout(200)
    d["tab_labor"] = page.evaluate("[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).length")
    page.click(".cat-tab[data-cat='all']")
    page.wait_for_timeout(200)

    # 검색
    page.fill("#mktSearch", "도배")
    page.wait_for_timeout(300)
    d["search_dobae"] = page.evaluate("[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).map(c=>c.getAttribute('data-name').slice(0,16))")
    page.fill("#mktSearch", "")
    page.wait_for_timeout(200)

    # 현장 시공 데모
    page.click("button[data-demo='field']")
    page.wait_for_timeout(400)
    d["demo_open"] = not page.locator("#demoSheet").is_hidden()
    d["demo_title"] = page.inner_text("#demoTitle")
    d["demo_msgs"] = page.eval_on_selector_all("#demoChat .dc p", "els => els.map(e => e.textContent.trim().slice(0,60))")
    d["demo_sum"] = page.inner_text("#demoSum").replace("\n", " | ")[:160]
    page.screenshot(path=f"{OUT}/fs-04-desktop-demo-field-1440.png")
    page.click("#demoClose")
    page.wait_for_timeout(200)

    # 내 분신 미리보기 — 활동 유형별 배지
    page.click(".side-toggle")
    page.wait_for_timeout(350)
    page.click(".side-nav a[data-nav='preview']")
    page.wait_for_timeout(500)
    page.fill("#twinKnow", "24평 아파트 도배·장판. 12년 현장. 철거 포함 여부와 자재 등급만 정하면 됩니다.")
    page.fill("#twinPrice", "현장 방문 견적 3만 원")
    page.select_option("#twinCat", index=8)
    page.click("#twinForm button[type='submit']")
    page.wait_for_timeout(300)
    d["twin_person_badge"] = page.inner_text("#twinPreview .mp-badges")
    page.check("#twinWhoChoice input[value='biz']")
    page.click("#twinForm button[type='submit']")
    page.wait_for_timeout(250)
    d["twin_biz_badge"] = page.inner_text("#twinPreview .mp-badges")
    page.check("#twinWhoChoice input[value='license']")
    page.click("#twinForm button[type='submit']")
    page.wait_for_timeout(250)
    d["twin_license_badge"] = page.inner_text("#twinPreview .mp-badges")
    page.locator("#twinPreview").screenshot(path=f"{OUT}/fs-05-desktop-twin-preview-license-1440.png")

    # 입점 자격 섹션
    page.locator("#who").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    page.screenshot(path=f"{OUT}/fs-06-desktop-who-1440.png")
    d["who_tags"] = page.eval_on_selector_all("#who .who-tag", "els => els.map(e => e.textContent.trim())")

    # 신청 폼 — 활동 유형
    page.goto(BASE + "#apply", wait_until="networkidle")
    page.wait_for_timeout(700)
    page.locator("#whoChoice").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    d["apply_biz_hint_before"] = page.inner_text("#f_biz_hint")
    page.check("#whoChoice input[value='person']")
    page.wait_for_timeout(200)
    d["apply_biz_hint_person"] = page.inner_text("#f_biz_hint")
    d["apply_who_picked"] = page.eval_on_selector_all("#whoChoice label.is-picked .cl-t", "els => els.map(e=>e.textContent.trim())")
    page.screenshot(path=f"{OUT}/fs-07-desktop-apply-activity-1440.png")
    d["js_errors_desktop"] = errs[:5]
    d["http_errors_desktop"] = bad[:5]
    ctx.close()

    # ---------------- 5개국어 ----------------
    lang_report = {}
    for lang in ["en", "ja", "zh", "vi"]:
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        e2 = []
        page.on("console", lambda m: e2.append(m.text[:160]) if m.type == "error" else None)
        page.goto(BASE + f"?lang={lang}", wait_until="networkidle", timeout=40000)
        page.wait_for_timeout(700)
        scan = page.evaluate(SCAN_JS)
        ovf = page.evaluate(OVF_JS)
        lang_report[lang] = {
            "hangul": scan["n"],
            "sample": scan["sample"][:4],
            "overflow": ovf["scrollW"] - ovf["clientW"],
            "tab_first": page.eval_on_selector_all(".cat-tab", "els => els.slice(0,3).map(e => e.textContent.trim())"),
            "who_head": page.inner_text("#who h2").replace("\n", " / "),
            "card_verify": page.eval_on_selector_all("#mktGrid .mc-verify", "els => els.slice(-3).map(e => e.textContent.trim())"),
            "errors": e2[:3],
        }
        page.click("button[data-demo='field']")
        page.wait_for_timeout(400)
        scan2 = page.evaluate(SCAN_JS)
        lang_report[lang]["hangul_demo"] = scan2["n"]
        lang_report[lang]["demo_sample"] = scan2["sample"][:4]
        page.screenshot(path=f"{OUT}/fs-08-{lang}-desktop-demo-1440.png")
        page.click("#demoClose")
        page.wait_for_timeout(200)
        page.screenshot(path=f"{OUT}/fs-08b-{lang}-desktop-market-1440.png")
        page.locator("#who").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.screenshot(path=f"{OUT}/fs-09-{lang}-who-1440.png")
        ctx.close()
    report["langs"] = lang_report

    # ---------------- 모바일 ----------------
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    em = []
    page.on("console", lambda m: em.append(m.text[:160]) if m.type == "error" else None)
    page.goto(BASE + "?lang=ko", wait_until="networkidle", timeout=40000)
    page.wait_for_timeout(600)
    m = {"overflow": page.evaluate("document.documentElement.scrollWidth - window.innerWidth")}
    page.screenshot(path=f"{OUT}/fs-10-mobile-hero-390.png")
    page.locator(".mkt-section").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/fs-11-mobile-market-390.png")
    page.click(".side-toggle")
    page.wait_for_timeout(400)
    page.screenshot(path=f"{OUT}/fs-12-mobile-drawer-390.png")
    m["drawer"] = page.eval_on_selector_all(".side-nav .sl-t", "els => els.map(e => e.textContent.trim())")
    page.click(".side-nav a[data-nav='who']")
    page.wait_for_timeout(700)
    page.screenshot(path=f"{OUT}/fs-13-mobile-who-390.png")
    m["who_visible"] = page.locator("#who").is_visible()
    page.click("button[data-demo='field']")
    page.wait_for_timeout(500)
    page.screenshot(path=f"{OUT}/fs-14-mobile-demo-field-390.png")
    page.click("#demoClose")
    page.click(".side-toggle")
    page.wait_for_timeout(350)
    page.click(".side-nav a[data-nav='packages']")
    page.wait_for_timeout(600)
    page.locator("#whoChoice").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/fs-15-mobile-apply-activity-390.png")
    m["errors"] = em[:5]
    m["overflow_end"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    report["mobile"] = m
    ctx.close()

    b.close()

report["desktop"] = d
print(json.dumps(report, ensure_ascii=False, indent=1))
