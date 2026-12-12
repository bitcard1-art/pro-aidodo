#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""사이드 메뉴(☰ 드로어) 검증: 열기/닫기 · 뷰 전환 · 5개국어 · 오버플로 · 콘솔 에러 · 스크린샷."""
import http.server, io, json, os, re, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
os.makedirs(OUT, exist_ok=True)
PORT = 8811
HANGUL = re.compile(r"[\uac00-\ud7a3]")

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
      wide.push(el.tagName.toLowerCase() + '.' + (el.className || '').toString().split(' ')[0] + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
    }
  });
  return { scrollW: de.scrollWidth, clientW: de.clientWidth, wide: wide.slice(0, 8) };
}"""

DRAWER_JS = """() => {
  const d = document.getElementById('sideDrawer');
  const t = document.getElementById('sideToggle');
  const items = [].slice.call(document.querySelectorAll('.side-nav a[data-nav]'));
  return {
    open: d ? d.classList.contains('is-open') : null,
    ariaHidden: d ? d.getAttribute('aria-hidden') : null,
    inert: d ? d.hasAttribute('inert') : null,
    expanded: t ? t.getAttribute('aria-expanded') : null,
    toggleLabel: t ? t.getAttribute('aria-label') : null,
    left: d ? Math.round(d.getBoundingClientRect().left) : null,
    width: d ? Math.round(d.getBoundingClientRect().width) : null,
    items: items.map(a => ({
      nav: a.getAttribute('data-nav'),
      t: (a.querySelector('.sl-t') || {}).textContent,
      d: (a.querySelector('.sl-d') || {}).textContent,
      cur: a.getAttribute('aria-current')
    })),
    install: !!document.getElementById('installBtn'),
    activeView: (document.querySelector('.view[data-view]:not([hidden])') || {}).id || null,
    hash: location.hash,
    sheetOpen: !document.getElementById('installSheet').hidden,
    bodyOverflow: document.body.style.overflow,
    scrollY: Math.round(window.scrollY)
  };
}"""

HANGUL_JS = """() => {
  const bad = [];
  const walk = (root) => {
    const it = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let n;
    while ((n = it.nextNode())) {
      const p = n.parentNode;
      if (!p) continue;
      const tag = p.nodeName;
      if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT') continue;
      if (/[\\uac00-\\uD7A3]/.test(n.nodeValue)) {
        const t = n.nodeValue.replace(/\\s+/g, ' ').trim();
        if (t) bad.push(t.slice(0, 80));
      }
    }
    document.querySelectorAll('[placeholder],[aria-label],[title],[alt]').forEach(el => {
      ['placeholder','aria-label','title','alt'].forEach(a => {
        const v = el.getAttribute(a);
        if (v && /[\\uac00-\\uD7A3]/.test(v)) bad.push(a + ': ' + v.slice(0, 50));
      });
    });
  };
  walk(document.body);
  return { n: bad.length, sample: bad.slice(0, 10) };
}"""

HDR_JS = """() => {
  const h = document.querySelector('.site-header');
  const vis = el => el && getComputedStyle(el).display !== 'none';
  const r = el => el ? el.getBoundingClientRect() : null;
  const parts = {
    toggle: r(document.getElementById('sideToggle')),
    brand: r(document.querySelector('.header-brand, .nav-inner .brand')),
    pro: r(document.querySelector('.nav-inner .brand-pro')),
    pills: r(document.querySelector('.nav-inner .lang-switch')),
    select: r(document.querySelector('.nav-inner .lang-select'))
  };
  return {
    headerH: h ? Math.round(h.getBoundingClientRect().height) : null,
    toggleVisible: vis(document.getElementById('sideToggle')),
    pillsVisible: vis(document.querySelector('.nav-inner .lang-switch')),
    selectVisible: vis(document.querySelector('.lang-select')),
    brandProVisible: vis(document.querySelector('.nav-inner .brand-pro')),
    headerNavCount: document.querySelectorAll('.nav-inner .nav-links a').length,
    headerInstall: !!document.querySelector('.nav-inner #installBtn, .nav-inner .nav-install'),
    rects: Object.fromEntries(Object.entries(parts).map(([k, v]) => [k, v ? [Math.round(v.left), Math.round(v.right), Math.round(v.top), Math.round(v.bottom)] : null])),
    langButtons: document.querySelectorAll('.nav-inner .lang-switch [data-lang]').length
  };
}"""

report = {"desktop": {}, "mobile": {}, "langs": {}}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)

    # ================= desktop 1440 =================
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    errs, bad = [], []
    page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    page.on("response", lambda r: bad.append((r.status, r.url[-60:])) if r.status >= 400 else None)
    page.goto(BASE, wait_until="networkidle", timeout=30000)
    page.wait_for_timeout(400)

    report["desktop"]["header"] = page.evaluate(HDR_JS)
    report["desktop"]["closed"] = page.evaluate(DRAWER_JS)
    report["desktop"]["ovf_closed"] = page.evaluate(OVF_JS)
    page.screenshot(path=os.path.join(OUT, "side-01-desktop-header-1440.png"))

    # 1) ☰ 열기
    page.click("#sideToggle")
    page.wait_for_timeout(450)
    report["desktop"]["opened"] = page.evaluate(DRAWER_JS)
    report["desktop"]["ovf_open"] = page.evaluate(OVF_JS)
    page.screenshot(path=os.path.join(OUT, "side-02-desktop-drawer-1440.png"))

    # 2) 내 분신 올리기 → #preview
    page.click('.side-nav a[data-nav="preview"]')
    page.wait_for_timeout(700)
    report["desktop"]["nav_preview"] = page.evaluate(DRAWER_JS)
    sec = page.evaluate("""() => { const el = document.getElementById('preview'); const r = el.getBoundingClientRect(); return {top: Math.round(r.top)}; }""")
    report["desktop"]["nav_preview"]["previewTop"] = sec["top"]
    page.screenshot(path=os.path.join(OUT, "side-03-desktop-preview-1440.png"))

    # 3) 어떻게 돈이 되나?
    page.click("#sideToggle"); page.wait_for_timeout(400)
    page.click('.side-nav a[data-nav="money"]'); page.wait_for_timeout(600)
    report["desktop"]["nav_money"] = page.evaluate(DRAWER_JS)
    page.screenshot(path=os.path.join(OUT, "side-04-desktop-money-1440.png"))

    # 4) 리노 패키지 신청
    page.click("#sideToggle"); page.wait_for_timeout(400)
    page.click('.side-nav a[data-nav="packages"]'); page.wait_for_timeout(600)
    report["desktop"]["nav_packages"] = page.evaluate(DRAWER_JS)
    page.screenshot(path=os.path.join(OUT, "side-05-desktop-packages-1440.png"))

    # 5) 앱 설치 (드로어 → 설치 안내)
    page.click("#sideToggle"); page.wait_for_timeout(400)
    page.click("#installBtn"); page.wait_for_timeout(500)
    report["desktop"]["install"] = page.evaluate(DRAWER_JS)
    page.screenshot(path=os.path.join(OUT, "side-06-desktop-install-sheet-1440.png"))
    page.click("#installClose"); page.wait_for_timeout(300)

    # 6) Escape 닫기
    page.click("#sideToggle"); page.wait_for_timeout(400)
    page.keyboard.press("Escape")
    page.wait_for_timeout(450)
    report["desktop"]["escape"] = page.evaluate(DRAWER_JS)

    # 7) 마켓 첫 화면 기능 유지
    page.goto(BASE + "#market", wait_until="networkidle"); page.wait_for_timeout(400)
    report["desktop"]["market"] = page.evaluate("""() => ({
      cats: document.querySelectorAll('.cat-tab').length,
      cards: document.querySelectorAll('#mktGrid .mkt-card').length,
      search: !!document.getElementById('mktSearch'),
      flow: document.querySelectorAll('.flow-strip .fs-steps li').length
    })""")
    page.fill("#mktSearch", "지방세"); page.wait_for_timeout(300)
    report["desktop"]["market"]["search_shown"] = page.evaluate("() => document.querySelectorAll('#mktGrid .mkt-card:not([hidden])').length")
    page.fill("#mktSearch", ""); page.wait_for_timeout(200)

    # 8) 조율 데모 모달
    page.click('[data-demo]'); page.wait_for_timeout(500)
    report["desktop"]["demo"] = page.evaluate("""() => ({
      open: !document.getElementById('demoSheet').hidden,
      msgs: document.querySelectorAll('#demoChat > *').length
    })""")
    page.click("#demoClose"); page.wait_for_timeout(300)

    # 9) 미리보기 폼
    page.goto(BASE + "#preview", wait_until="networkidle"); page.wait_for_timeout(400)
    page.fill("#twinPrice", "3,000원")
    page.fill("#twinKnow", "소규모 사업자의 신고 전 점검. 15년 400건.")
    page.click("#twinForm button[type=submit]"); page.wait_for_timeout(500)
    report["desktop"]["preview_form"] = page.evaluate("""() => ({
      card: !!document.querySelector('#twinPreview .mp-name'),
      cardName: (document.querySelector('#twinPreview .mp-name') || {}).textContent || null,
      text: (document.getElementById('twinPreview').textContent || '').replace(/\\s+/g,' ').slice(0, 90)
    })""")
    page.screenshot(path=os.path.join(OUT, "side-07-desktop-preview-form-1440.png"))

    report["desktop"]["console"] = errs[:10]
    report["desktop"]["http400"] = bad[:10]
    ctx.close()

    # ================= 언어별 (데스크톱) =================
    for lang in ("ko", "en", "vi", "ja", "zh"):
        lctx = b.new_context(viewport={"width": 1440, "height": 900})
        lp = lctx.new_page()
        lerr = []
        lp.on("console", lambda m: lerr.append(m.text[:160]) if m.type == "error" else None)
        lp.on("pageerror", lambda e: lerr.append("pageerror: " + str(e)[:160]))
        lp.goto(BASE + "?lang=" + lang, wait_until="networkidle", timeout=30000)
        lp.wait_for_timeout(500)
        lp.click("#sideToggle")
        lp.wait_for_timeout(500)
        info = lp.evaluate(DRAWER_JS)
        info["hangul"] = lp.evaluate(HANGUL_JS)
        info["ovf"] = lp.evaluate(OVF_JS)
        info["console"] = lerr[:5]
        info["docLang"] = lp.evaluate("() => document.documentElement.lang")
        report["langs"][lang] = info
        lp.screenshot(path=os.path.join(OUT, f"side-lang-{lang}-drawer-1440.png"))
        lctx.close()

    # ================= mobile 390 =================
    m = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    mp = m.new_page()
    merr = []
    mp.on("console", lambda x: merr.append(x.text[:160]) if x.type == "error" else None)
    mp.on("pageerror", lambda e: merr.append("pageerror: " + str(e)[:160]))
    mp.goto(BASE, wait_until="networkidle", timeout=30000)
    mp.wait_for_timeout(500)
    report["mobile"]["header"] = mp.evaluate(HDR_JS)
    report["mobile"]["ovf_closed"] = mp.evaluate(OVF_JS)
    mp.screenshot(path=os.path.join(OUT, "side-08-mobile-header-390.png"))

    mp.click("#sideToggle"); mp.wait_for_timeout(500)
    report["mobile"]["opened"] = mp.evaluate(DRAWER_JS)
    report["mobile"]["ovf_open"] = mp.evaluate(OVF_JS)
    mp.screenshot(path=os.path.join(OUT, "side-09-mobile-drawer-390.png"))

    mp.click('.side-nav a[data-nav="packages"]'); mp.wait_for_timeout(700)
    report["mobile"]["nav_packages"] = mp.evaluate(DRAWER_JS)
    mp.screenshot(path=os.path.join(OUT, "side-10-mobile-packages-390.png"))

    # 스크림 탭으로 닫기
    mp.click("#sideToggle"); mp.wait_for_timeout(450)
    mp.click("#sideScrim", position={"x": 370, "y": 300}); mp.wait_for_timeout(500)
    report["mobile"]["scrim_close"] = mp.evaluate(DRAWER_JS)

    # 모바일 언어 전환 → 드로어 번역
    mp.click("#sideToggle"); mp.wait_for_timeout(400)
    mp.click("#sideDrawer .sd-close"); mp.wait_for_timeout(400)
    mp.select_option("#langSelect", "ja"); mp.wait_for_timeout(700)
    mp.click("#sideToggle"); mp.wait_for_timeout(500)
    report["mobile"]["ja"] = mp.evaluate(DRAWER_JS)
    report["mobile"]["ja"]["hangul"] = mp.evaluate(HANGUL_JS)
    report["mobile"]["ja"]["ovf"] = mp.evaluate(OVF_JS)
    mp.screenshot(path=os.path.join(OUT, "side-11-mobile-drawer-ja-390.png"))

    report["mobile"]["console"] = merr[:8]
    m.close()

    # 320px 아주 좁은 화면 헤더
    s = b.new_context(viewport={"width": 320, "height": 720}, device_scale_factor=2, is_mobile=True, has_touch=True)
    sp = s.new_page()
    sp.goto(BASE, wait_until="networkidle", timeout=30000); sp.wait_for_timeout(400)
    report["mobile"]["narrow320"] = {"header": sp.evaluate(HDR_JS), "ovf": sp.evaluate(OVF_JS)}
    sp.screenshot(path=os.path.join(OUT, "side-12-mobile-320.png"))
    s.close()

    b.close()

io.open("tools/side_report.json", "w", encoding="utf-8").write(json.dumps(report, ensure_ascii=False, indent=1))

d = report["desktop"]
print("== desktop header ==", json.dumps(d["header"].get("rects"), ensure_ascii=False))
print("   headerH:", d["header"]["headerH"], "toggle:", d["header"]["toggleVisible"],
      "pills:", d["header"]["pillsVisible"], "select:", d["header"]["selectVisible"],
      "headerNav:", d["header"]["headerNavCount"], "headerInstall:", d["header"]["headerInstall"])
print("   closed:", {k: d["closed"][k] for k in ("open", "ariaHidden", "inert", "expanded", "left", "width")})
print("   ovf closed:", d["ovf_closed"]["scrollW"], "/", d["ovf_closed"]["clientW"], d["ovf_closed"]["wide"])
print("   opened:", {k: d["opened"][k] for k in ("open", "ariaHidden", "inert", "expanded", "left", "width")},
      "| items:", [(i["nav"], i["t"], i["cur"]) for i in d["opened"]["items"]])
print("   ovf open:", d["ovf_open"]["scrollW"], "/", d["ovf_open"]["clientW"], d["ovf_open"]["wide"])
for k in ("nav_preview", "nav_money", "nav_packages"):
    v = d[k]
    print("  ", k, "| hash:", v["hash"], "| view:", v["activeView"], "| open:", v["open"], "| active:", [i["nav"] for i in v["items"] if i["cur"]], "| previewTop:", v.get("previewTop"), "| scrollY:", v["scrollY"])
print("   install:", {k: d["install"][k] for k in ("sheetOpen", "open", "bodyOverflow")})
print("   escape:", {k: d["escape"][k] for k in ("open", "ariaHidden", "inert", "expanded", "toggleLabel", "bodyOverflow")})
print("   market:", d["market"], "| demo:", d["demo"], "| form:", d["preview_form"])
print("   console:", d["console"], "| 400:", d["http400"])
for lang, v in report["langs"].items():
    print("  lang", lang, "| docLang:", v["docLang"], "| hangul:", v["hangul"]["n"], v["hangul"]["sample"][:4],
          "| ovf:", v["ovf"]["scrollW"], "/", v["ovf"]["clientW"], "| items:", [i["t"] for i in v["items"]], "| err:", v["console"])
mm = report["mobile"]
print("== mobile 390 header ==", json.dumps(mm["header"]["rects"], ensure_ascii=False))
print("   headerH:", mm["header"]["headerH"], "select:", mm["header"]["selectVisible"], "pills:", mm["header"]["pillsVisible"])
print("   ovf closed:", mm["ovf_closed"]["scrollW"], "/", mm["ovf_closed"]["clientW"], mm["ovf_closed"]["wide"])
print("   opened:", {k: mm["opened"][k] for k in ("open", "left", "width", "expanded", "bodyOverflow")})
print("   ovf open:", mm["ovf_open"]["scrollW"], "/", mm["ovf_open"]["clientW"], mm["ovf_open"]["wide"])
print("   packages:", mm["nav_packages"]["hash"], mm["nav_packages"]["activeView"], "scrollY", mm["nav_packages"]["scrollY"])
print("   scrim close:", {k: mm["scrim_close"][k] for k in ("open", "bodyOverflow")})
print("   ja:", {k: mm["ja"][k] for k in ("open",)}, [i["t"] for i in mm["ja"]["items"]], "hangul:", mm["ja"]["hangul"]["n"], mm["ja"]["hangul"]["sample"][:4],
      "ovf:", mm["ja"]["ovf"]["scrollW"], "/", mm["ja"]["ovf"]["clientW"])
print("   console:", mm["console"])
print("== 320 ==", json.dumps(mm["narrow320"]["header"]["rects"], ensure_ascii=False), "ovf:", mm["narrow320"]["ovf"]["scrollW"], "/", mm["narrow320"]["ovf"]["clientW"], mm["narrow320"]["ovf"]["wide"])
