#!/usr/bin/env python3
"""Live verification for https://pro.aidodo.kr/ and https://showcase.aidodo.kr/."""
import json, os, sys
from playwright.sync_api import sync_playwright

OUT_PRO = "/workspace/work/pro-aidodo/screenshots"
OUT_SHO = "/workspace/work/showcase-aidodo/screenshots"
os.makedirs(OUT_PRO, exist_ok=True)
os.makedirs(OUT_SHO, exist_ok=True)

report = {}

def net_issues(page, bucket):
    def on_resp(r):
        try:
            if r.status >= 400:
                bucket.append((r.status, r.url[:120]))
        except Exception:
            pass
    page.on("response", on_resp)

def run():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell")

        # ---------- pro.aidodo.kr : desktop ----------
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=1)
        page = ctx.new_page()
        errs, bad = [], []
        page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
        net_issues(page, bad)
        resp = page.goto("https://pro.aidodo.kr/", wait_until="networkidle", timeout=60000)
        pr = {"status": resp.status, "title": page.title(), "url": page.url}
        pr["h1"] = page.inner_text("h1")[:120] if page.locator("h1").count() else None
        pr["overflow"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        pr["css_loaded"] = page.evaluate(
            "getComputedStyle(document.querySelector('.mkt-chip')||document.body).getPropertyValue('--navy').trim()")
        page.screenshot(path=f"{OUT_PRO}/live-01-desktop-top-1440.png")

        # products
        page.locator("#products").scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        page.screenshot(path=f"{OUT_PRO}/live-02-desktop-products-1440.png")

        # category filter
        page.locator("#experts").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.screenshot(path=f"{OUT_PRO}/live-03-desktop-market-1440.png")
        vis = lambda: page.evaluate(
            "[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).map(c=>c.getAttribute('data-cat'))")
        pr["filter_all"] = vis()
        page.locator(".mkt-chip[data-cat='tax']").click()
        page.wait_for_timeout(300)
        pr["filter_tax"] = vis()
        pr["filter_tax_pressed"] = page.get_attribute(".mkt-chip[data-cat='tax']", "aria-pressed")
        page.screenshot(path=f"{OUT_PRO}/live-04-desktop-market-filter-tax-1440.png")
        page.locator(".mkt-chip[data-cat='all']").click()
        page.wait_for_timeout(200)
        pr["filter_back_all"] = vis()

        # PANC twin preview demo
        page.locator("#preview").scroll_into_view_if_needed()
        page.fill("#mkName", "김세무 세무사")
        page.select_option("#mkCat", label="세무 · 지방세")
        page.fill("#mkKnow", "소규모 사업자의 지방세·종합소득세 신고 전 점검. 15년 400건. 신고는 하지 않고 점검표만 만듭니다.")
        page.fill("#mkPrice", "3만 원")
        page.click("#mkForm button[type=submit]")
        page.wait_for_timeout(400)
        prev = page.inner_text("#mkPreview")
        pr["preview_ok"] = ("김세무" in prev) and ("24시간 응대" in prev)
        page.screenshot(path=f"{OUT_PRO}/live-05-desktop-preview-card-1440.png")

        # RFQ form: block the API to confirm the graceful fallback path (does not touch the API)
        page.route("https://b2b-aidodo-api.onrender.com/**", lambda route: route.abort())
        page.locator("#apply").scroll_into_view_if_needed()
        page.wait_for_timeout(300)
        page.screenshot(path=f"{OUT_PRO}/live-06-desktop-apply-1440.png")
        pr["apply_fields"] = page.evaluate(
            "[...document.querySelectorAll('#rfqForm input,#rfqForm select,#rfqForm textarea')].map(e=>e.id).filter(Boolean)")

        pr["console_errors"] = errs[:10]
        pr["bad_requests"] = bad[:10]
        report["pro_desktop"] = pr
        ctx.close()

        # ---------- pro.aidodo.kr : mobile ----------
        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True,
                            has_touch=True, user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
        page = ctx.new_page()
        errs2, bad2 = [], []
        page.on("console", lambda m: errs2.append(m.text[:200]) if m.type == "error" else None)
        net_issues(page, bad2)
        resp = page.goto("https://pro.aidodo.kr/", wait_until="networkidle", timeout=60000)
        mr = {"status": resp.status}
        mr["overflow"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        page.screenshot(path=f"{OUT_PRO}/live-07-mobile-top-390.png")
        page.locator("#experts").scroll_into_view_if_needed(); page.wait_for_timeout(300)
        page.locator(".mkt-chip[data-cat='trade']").click(); page.wait_for_timeout(300)
        mr["filter_trade_mobile"] = page.evaluate(
            "[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).map(c=>c.getAttribute('data-cat'))")
        page.screenshot(path=f"{OUT_PRO}/live-08-mobile-market-390.png")
        page.locator("#preview").scroll_into_view_if_needed(); page.wait_for_timeout(300)
        page.fill("#mkName", "박노무 법무사"); page.fill("#mkKnow", "근로계약서·정관 1차 검토, 판례 요약까지.")
        page.click("#mkForm button[type=submit]"); page.wait_for_timeout(300)
        mr["preview_mobile_ok"] = "박노무" in page.inner_text("#mkPreview")
        page.screenshot(path=f"{OUT_PRO}/live-09-mobile-preview-390.png")
        page.locator("#apply").scroll_into_view_if_needed(); page.wait_for_timeout(300)
        page.screenshot(path=f"{OUT_PRO}/live-10-mobile-apply-390.png")
        mr["overflow_after"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        mr["console_errors"] = errs2[:10]
        mr["bad_requests"] = bad2[:10]
        report["pro_mobile"] = mr
        ctx.close()

        # ---------- showcase.aidodo.kr ----------
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        errs3, bad3 = [], []
        page.on("console", lambda m: errs3.append(m.text[:200]) if m.type == "error" else None)
        net_issues(page, bad3)
        resp = page.goto("https://showcase.aidodo.kr/", wait_until="networkidle", timeout=60000)
        sr = {"status": resp.status, "title": page.title()}
        sr["h1"] = page.inner_text("h1")[:120] if page.locator("h1").count() else None
        sr["overflow"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
        page.screenshot(path=f"{OUT_SHO}/live-01-desktop-top-1440.png")
        page.screenshot(path=f"{OUT_SHO}/live-02-desktop-full-1440.png", full_page=True)
        # EN toggle
        try:
            page.locator("text=/^EN$/").first.click(timeout=3000)
            page.wait_for_timeout(600)
            sr["en_h1"] = page.inner_text("h1")[:120]
            page.screenshot(path=f"{OUT_SHO}/live-03-desktop-en-1440.png")
        except Exception as e:
            sr["en_toggle_error"] = str(e)[:150]
        sr["console_errors"] = errs3[:10]
        sr["bad_requests"] = bad3[:10]
        report["showcase_desktop"] = sr
        ctx.close()

        ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True,
                            user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1")
        page = ctx.new_page()
        errs4, bad4 = [], []
        page.on("console", lambda m: errs4.append(m.text[:200]) if m.type == "error" else None)
        net_issues(page, bad4)
        resp = page.goto("https://showcase.aidodo.kr/", wait_until="networkidle", timeout=60000)
        sm = {"status": resp.status, "overflow": page.evaluate("document.documentElement.scrollWidth - window.innerWidth")}
        page.screenshot(path=f"{OUT_SHO}/live-04-mobile-top-390.png")
        page.screenshot(path=f"{OUT_SHO}/live-05-mobile-full-390.png", full_page=True)
        sm["console_errors"] = errs4[:10]
        sm["bad_requests"] = bad4[:10]
        report["showcase_mobile"] = sm
        ctx.close()
        b.close()

run()
print(json.dumps(report, ensure_ascii=False, indent=2))
