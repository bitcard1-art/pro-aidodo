#!/usr/bin/env python3
"""라이브 검증: https://pro.aidodo.kr/ (마켓 퍼스트 + PWA)."""
import json, os, time
from playwright.sync_api import sync_playwright

OUT = "/workspace/work/pro-aidodo/screenshots"
os.makedirs(OUT, exist_ok=True)
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = "https://pro.aidodo.kr/"
report = {}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)

    # ---- desktop ----
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    errs, bad = [], []
    page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
    page.on("response", lambda r: bad.append((r.status, r.url[:100])) if r.status >= 400 else None)
    resp = page.goto(BASE, wait_until="networkidle", timeout=60000)
    d = {"status": resp.status, "title": page.title(), "h1": page.inner_text("h1")[:90]}
    d["cards"] = page.locator("#mktGrid .mkt-card").count()
    d["cat_tabs"] = page.locator(".cat-tab").count()
    d["search"] = page.is_visible("#mktSearch")
    d["overflow"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    d["verify"] = {"real": page.locator(".mc-verify.is-real").count(), "example": page.locator(".mc-verify.is-example").count()}
    page.screenshot(path=f"{OUT}/live-01-desktop-market-1440.png")
    page.screenshot(path=f"{OUT}/live-01b-desktop-market-full-1440.png", full_page=True)

    page.click("[data-demo='tax']"); page.wait_for_timeout(350)
    d["demo"] = page.is_visible("#demoSheet")
    page.screenshot(path=f"{OUT}/live-02-desktop-demo-1440.png")
    page.click("#demoClose")

    page.locator("#preview").scroll_into_view_if_needed(); page.wait_for_timeout(300)
    page.fill("#twinKnow", "소규모 사업자의 지방세 신고 전 점검. 15년 400건. 점검표만 만듭니다.")
    page.check("#twinBillChoice input[value='time']")
    page.fill("#twinPrice", "3,000원")
    page.click("#twinForm button[type=submit]")
    page.wait_for_timeout(300)
    d["preview"] = "시간 과금" in page.inner_text("#twinPreview")
    page.screenshot(path=f"{OUT}/live-03-desktop-preview-1440.png")

    page.click(".nav-links a[data-nav='money']"); page.wait_for_timeout(400)
    d["money"] = page.is_visible("#view-money")
    page.screenshot(path=f"{OUT}/live-04-desktop-money-1440.png")
    page.screenshot(path=f"{OUT}/live-04b-desktop-money-full-1440.png", full_page=True)

    page.click(".nav-links a[data-nav='packages']"); page.wait_for_timeout(400)
    d["packages"] = page.is_visible("#view-packages")
    page.screenshot(path=f"{OUT}/live-05-desktop-packages-1440.png")
    page.locator("#apply").scroll_into_view_if_needed(); page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/live-06-desktop-apply-1440.png")

    # PWA assets + headers
    for path in ["/manifest.webmanifest", "/sw.js", "/assets/icons/icon-192.png",
                 "/assets/icons/icon-512.png", "/assets/icons/maskable-512.png", "/assets/icons/apple-touch-icon.png"]:
        r = page.request.get(BASE.rstrip("/") + path)
        d["http" + path] = {"status": r.status, "type": r.headers.get("content-type", "")}
    man = json.loads(page.request.get(BASE + "manifest.webmanifest").text())
    d["manifest"] = {"name": man.get("name"), "display": man.get("display"), "icons": [i["sizes"] for i in man["icons"]]}
    page.wait_for_timeout(2000)
    d["sw"] = page.evaluate("navigator.serviceWorker.getRegistrations().then(r=>r.length)")
    d["install_btn"] = page.is_visible("#installBtn")
    page.click("#installBtn"); page.wait_for_timeout(300)
    d["install_sheet"] = page.is_visible("#installSheet")
    page.screenshot(path=f"{OUT}/live-12-desktop-install-1440.png")
    page.click("#installClose")
    page.goto(BASE + "#preview", wait_until="networkidle"); page.wait_for_timeout(700)
    d["deep_preview"] = {"market": page.is_visible("#view-market"), "scrolled": page.evaluate("window.scrollY > 200")}
    d["console_errors"] = errs[:8]
    d["bad_requests"] = bad[:8]
    report["desktop"] = d
    ctx.close()

    # ---- mobile ----
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                        user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
    page = ctx.new_page()
    errs2, bad2 = [], []
    page.on("console", lambda m: errs2.append(m.text[:200]) if m.type == "error" else None)
    page.on("response", lambda r: bad2.append((r.status, r.url[:100])) if r.status >= 400 else None)
    page.goto(BASE, wait_until="networkidle", timeout=60000)
    m = {"overflow": page.evaluate("document.documentElement.scrollWidth - window.innerWidth")}
    page.screenshot(path=f"{OUT}/live-07-mobile-market-390.png")
    page.click("[data-demo='it']"); page.wait_for_timeout(300)
    m["demo"] = page.is_visible("#demoSheet")
    page.screenshot(path=f"{OUT}/live-08-mobile-demo-390.png")
    page.click("#demoClose"); page.wait_for_timeout(200)
    page.click("#menuBtn"); page.wait_for_timeout(250)
    page.screenshot(path=f"{OUT}/live-09-mobile-menu-390.png")
    page.click("#navLinks a[data-nav='packages']"); page.wait_for_timeout(450)
    m["packages"] = page.is_visible("#view-packages")
    page.goto(BASE + "#packages", wait_until="networkidle"); page.wait_for_timeout(400)
    page.screenshot(path=f"{OUT}/live-10-mobile-packages-390.png")
    page.evaluate("document.getElementById('apply').scrollIntoView()"); page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/live-11-mobile-apply-390.png")
    m["overflow_after"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    page.goto(BASE, wait_until="networkidle"); page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/live-07b-mobile-market-full-390.png", full_page=True)
    m["console_errors"] = errs2[:8]
    m["bad_requests"] = bad2[:8]
    report["mobile"] = m
    ctx.close()
    b.close()

print(json.dumps(report, ensure_ascii=False, indent=2))
