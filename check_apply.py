#!/usr/bin/env python3
"""Confirms the /apply form's behaviour when the RFQ API cannot be reached from pro.aidodo.kr
(the API's CORS allow-list is b2b.aidodo.kr / aidodo.kr only, so a real visitor's browser is
blocked at the preflight). The route is aborted here so nothing is sent to the API."""
import json
from playwright.sync_api import sync_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
out = {}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.route("https://b2b-aidodo-api.onrender.com/**", lambda r: r.abort())
    page.goto("https://pro.aidodo.kr/", wait_until="networkidle", timeout=60000)
    page.locator("#apply").scroll_into_view_if_needed()
    page.check("input[name='product'][value='p40']")
    page.fill("#f_company", "테스트상사")
    page.fill("#f_name", "검증 담당")
    page.fill("#f_email", "test@example.com")
    page.fill("#f_phone", "010-0000-0000")
    page.fill("#f_task", "배포 검증용 입력입니다. 실제 접수는 하지 않습니다.")
    page.check("#f_consent")
    page.click("#proForm button[type=submit]")
    page.wait_for_timeout(1500)
    body = page.inner_text("#apply")
    out["shows_fallback"] = "자동 접수에 실패했습니다" in body
    out["shows_not_received"] = "아직 접수되지 않았습니다" in body
    mail = page.get_attribute("#mailBtn", "href") if page.locator("#mailBtn").count() else None
    out["mailto_ready"] = bool(mail and mail.startswith("mailto:") and "test%40example.com" in mail)
    out["result_snippet"] = " ".join(body.split())[:400]
    page.screenshot(path="/workspace/work/pro-aidodo/screenshots/live-11-desktop-apply-fallback-1440.png")
    ctx.close(); b.close()

print(json.dumps(out, ensure_ascii=False, indent=2))
