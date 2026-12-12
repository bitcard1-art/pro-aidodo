#!/usr/bin/env python3
"""pro.aidodo.kr — 내 계정(통합 회원) 연결 검증: 헤더·드로어·푸터, 5개국어, 콘솔 에러."""
import json, os
from playwright.sync_api import sync_playwright

BASE = os.environ.get("PRO_URL", "http://127.0.0.1:8124/")
OUT = os.environ.get("PRO_OUT", "/workspace/work/pro-aidodo/screenshots")
os.makedirs(OUT, exist_ok=True)
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
ACC = "https://cloud.aidodo.kr/account/"

report = {}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    for tag, vp, mobile in [("desktop-1440", {"width": 1440, "height": 900}, False),
                            ("mobile-390", {"width": 390, "height": 844}, True)]:
        ctx = b.new_context(viewport=vp, device_scale_factor=1, is_mobile=mobile, has_touch=mobile)
        page = ctx.new_page()
        msgs = []
        page.on("console", lambda m: msgs.append(f"{m.type}: {m.text[:160]}") if m.type in ("error", "warning") else None)
        page.on("pageerror", lambda e: msgs.append(f"pageerror: {str(e)[:160]}"))
        resp = page.goto(BASE, wait_until="networkidle", timeout=60000)
        page.wait_for_timeout(800)

        head_acc = page.locator("header a.nav-account")
        r = {
            "tag": tag,
            "status": resp.status if resp else None,
            "header_account": head_acc.count(),
            "header_href": head_acc.first.get_attribute("href") if head_acc.count() else None,
            "header_label": head_acc.first.inner_text().strip() if head_acc.count() else None,
            "header_visible": head_acc.first.is_visible() if head_acc.count() else False,
            "footer_account": page.locator(f'footer a[href="{ACC}"]').count(),
            "overflow": page.evaluate("document.documentElement.scrollWidth - window.innerWidth"),
            "console": msgs,
        }
        page.screenshot(path=f"{OUT}/{tag}-10-header-account.png", clip={"x": 0, "y": 0, "width": vp["width"], "height": 120})

        # 드로어 열기
        page.click("#sideToggle")
        page.wait_for_timeout(500)
        drawer_acc = page.locator(f'#sideDrawer a[href="{ACC}"]')
        r["drawer_account"] = drawer_acc.count()
        r["drawer_label"] = drawer_acc.first.inner_text().replace("\n", " / ").strip() if drawer_acc.count() else None
        page.screenshot(path=f"{OUT}/{tag}-11-drawer-account.png")
        page.click("#sideClose")
        page.wait_for_timeout(400)

        # 언어별 라벨
        langs = {}
        for lg in ["en", "vi", "ja", "zh"]:
            page.goto(f"{BASE}?lang={lg}", wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(700)
            langs[lg] = {
                "header": page.locator("header a.nav-account .lbl").inner_text().strip(),
                "footer": page.locator(f'footer a[href="{ACC}"]').first.inner_text().strip(),
            }
            if lg == "en":
                page.screenshot(path=f"{OUT}/{tag}-12-header-account-en.png",
                                clip={"x": 0, "y": 0, "width": vp["width"], "height": 120})
        r["langs"] = langs
        report[tag] = r
        ctx.close()
    b.close()

print(json.dumps(report, ensure_ascii=False, indent=2))
