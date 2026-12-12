#!/usr/bin/env python3
"""로컬 검증: 마켓(검색·분야·조율 데모) · 미리보기(과금 방식) · 3뷰 라우팅 · PWA · 반응형."""
import functools, http.server, json, os, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
os.makedirs(OUT, exist_ok=True)
PORT = 8791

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
report = {}
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)

    # ---------------- desktop ----------------
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
    page = ctx.new_page()
    errs, bad = [], []
    page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
    page.on("response", lambda r: bad.append((r.status, r.url[:100])) if r.status >= 400 else None)
    resp = page.goto(BASE, wait_until="networkidle", timeout=30000)
    d = {"status": resp.status, "title": page.title(), "h1": page.inner_text("h1")[:80]}
    d["market_visible"] = page.is_visible("#view-market")
    d["money_hidden"] = not page.is_visible("#view-money")
    d["packages_hidden"] = not page.is_visible("#view-packages")
    d["cards"] = page.locator("#mktGrid .mkt-card").count()
    d["search_visible"] = page.is_visible("#mktSearch")
    d["cat_tabs"] = page.locator(".cat-tab").count()
    d["overflow"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    d["verify_real"] = page.locator("#mktGrid .mc-verify.is-real").count()
    d["verify_example"] = page.locator("#mktGrid .mc-verify.is-example").count()
    page.screenshot(path=f"{OUT}/new-01-desktop-market-1440.png")
    page.screenshot(path=f"{OUT}/new-01b-desktop-market-full-1440.png", full_page=True)

    # category filter
    page.click(".cat-tab[data-cat='tax']"); page.wait_for_timeout(250)
    d["tab_tax"] = page.evaluate("[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).map(c=>c.getAttribute('data-cat'))")
    d["tab_tax_pressed"] = page.get_attribute(".cat-tab[data-cat='tax']", "aria-pressed")
    page.click(".cat-tab[data-cat='all']"); page.wait_for_timeout(200)

    # search
    page.fill("#mktSearch", "특허"); page.wait_for_timeout(350)
    d["search_count"] = page.inner_text("#mktCount")
    d["search_result"] = page.evaluate("[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).map(c=>c.getAttribute('data-cat'))")
    page.fill("#mktSearch", ""); page.wait_for_timeout(250)
    page.fill("#mktSearch", "없는검색어zzz"); page.wait_for_timeout(250)
    d["empty_state"] = page.is_visible("#mktEmpty")
    page.click("#mktReset"); page.wait_for_timeout(250)

    # demo modal
    page.click("[data-demo='tax']"); page.wait_for_timeout(350)
    d["demo_open"] = page.is_visible("#demoSheet")
    d["demo_chat"] = page.inner_text("#demoChat")[:160]
    d["demo_sum"] = page.inner_text("#demoSum")
    page.screenshot(path=f"{OUT}/new-02-desktop-demo-1440.png")
    page.click("#demoClose"); page.wait_for_timeout(200)
    d["demo_closed"] = not page.is_visible("#demoSheet")

    # preview + billing choice
    page.locator("#preview").scroll_into_view_if_needed(); page.wait_for_timeout(250)
    page.fill("#twinKnow", "소규모 사업자의 지방세 신고 전 점검. 15년 400건. 점검표만 만듭니다.")
    page.select_option("#twinCat", label="세무 · 지방세")
    page.check("#twinBillChoice input[value='time']")
    page.fill("#twinPrice", "3,000원")
    page.click("#twinForm button[type=submit]"); page.wait_for_timeout(250)
    pv = page.inner_text("#twinPreview")
    d["preview_time_ok"] = ("시간 과금" in pv) and ("3,000원" in pv) and ("24시간 조율" in pv) and ("자격·면허 검증 후 게시" in pv)
    page.screenshot(path=f"{OUT}/new-03-desktop-preview-1440.png")
    page.check("#twinBillChoice input[value='case']"); page.wait_for_timeout(150)
    d["price_label_case"] = page.inner_text("#twinPriceLabel")
    page.fill("#twinPrice", "3만 원")
    page.click("#twinForm button[type=submit]"); page.wait_for_timeout(250)
    pv2 = page.inner_text("#twinPreview")
    d["preview_case_ok"] = ("건당" in pv2) and ("3만 원" in pv2)

    # money view
    page.click(".nav-links a[data-nav='money']"); page.wait_for_timeout(450)
    d["money_visible"] = page.is_visible("#view-money")
    d["money_hash"] = page.evaluate("location.hash")
    d["money_steps"] = page.locator(".mkt-step").count()
    d["rate_rows"] = page.locator(".rate-table tbody tr").count()
    d["money_overflow"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    page.screenshot(path=f"{OUT}/new-04-desktop-money-1440.png")
    page.screenshot(path=f"{OUT}/new-04b-desktop-money-full-1440.png", full_page=True)

    # packages view
    page.click(".nav-links a[data-nav='packages']"); page.wait_for_timeout(400)
    d["packages_visible"] = page.is_visible("#view-packages")
    page.screenshot(path=f"{OUT}/new-05-desktop-packages-1440.png")
    page.locator("#p80 a[data-product='p80']").click(); page.wait_for_timeout(700)
    d["p80_checked"] = page.is_checked("#proForm input[name='product'][value='p80']")
    page.screenshot(path=f"{OUT}/new-06-desktop-apply-1440.png")

    # deep links
    page.goto(BASE + "#money", wait_until="networkidle"); page.wait_for_timeout(300)
    d["deep_money"] = page.is_visible("#view-money")
    page.goto(BASE + "#apply", wait_until="networkidle"); page.wait_for_timeout(700)
    d["deep_apply_view"] = page.is_visible("#view-packages")
    d["deep_apply_scrolled"] = page.evaluate("window.scrollY > 500")

    # PWA assets
    for path in ["/manifest.webmanifest", "/assets/icons/icon-192.png", "/assets/icons/icon-512.png",
                 "/assets/icons/maskable-512.png", "/assets/icons/apple-touch-icon.png", "/sw.js"]:
        r = page.request.get(BASE.rstrip("/") + path)
        d["http" + path] = r.status
    man = json.loads(page.request.get(BASE + "manifest.webmanifest").text())
    d["manifest"] = {"name": man.get("name"), "display": man.get("display"), "icons": [i["sizes"] for i in man["icons"]]}
    page.wait_for_timeout(1500)
    d["sw_registered"] = page.evaluate("navigator.serviceWorker.getRegistrations().then(r=>r.length)")
    page.click("#installBtn"); page.wait_for_timeout(300)
    d["install_sheet"] = page.is_visible("#installSheet")
    page.click("#installClose")
    d["console_errors"] = errs[:8]
    d["bad_requests"] = bad[:8]
    report["desktop"] = d
    ctx.close()

    # ---------------- mobile ----------------
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent="Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36")
    page = ctx.new_page()
    errs2, bad2 = [], []
    page.on("console", lambda m: errs2.append(m.text[:200]) if m.type == "error" else None)
    page.on("response", lambda r: bad2.append((r.status, r.url[:100])) if r.status >= 400 else None)
    page.goto(BASE, wait_until="networkidle", timeout=30000)
    m = {"overflow": page.evaluate("document.documentElement.scrollWidth - window.innerWidth")}
    page.screenshot(path=f"{OUT}/new-07-mobile-market-390.png")
    page.screenshot(path=f"{OUT}/new-07b-mobile-market-full-390.png", full_page=True)
    page.click("[data-demo='it']"); page.wait_for_timeout(300)
    m["demo_open"] = page.is_visible("#demoSheet")
    page.screenshot(path=f"{OUT}/new-08-mobile-demo-390.png")
    page.click("#demoClose"); page.wait_for_timeout(200)
    page.click("#menuBtn"); page.wait_for_timeout(250)
    m["drawer_open"] = page.is_visible("#navLinks a[data-nav='money']")
    page.screenshot(path=f"{OUT}/new-09-mobile-menu-390.png")
    page.click("#navLinks a[data-nav='packages']"); page.wait_for_timeout(450)
    m["packages_visible"] = page.is_visible("#view-packages")
    page.screenshot(path=f"{OUT}/new-10-mobile-packages-390.png")
    page.evaluate("document.getElementById('apply').scrollIntoView()"); page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/new-11-mobile-apply-390.png")
    m["overflow_after"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    m["console_errors"] = errs2[:8]
    m["bad_requests"] = bad2[:8]
    report["mobile"] = m
    ctx.close()
    b.close()

srv.shutdown()
print(json.dumps(report, ensure_ascii=False, indent=2))
