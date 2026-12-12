#!/usr/bin/env python3
"""로컬 검증: 사람 또는 AI 비서 ↔ PANC 분신 문구·데모 토글·반응형."""
import functools, http.server, json, os, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
os.makedirs(OUT, exist_ok=True)
PORT = 8793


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
d = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)

    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    errs = []
    page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    resp = page.goto(BASE, wait_until="networkidle", timeout=30000)
    d["status"] = resp.status
    d["title"] = page.title()
    d["h1"] = page.inner_text("h1")
    d["lead"] = page.inner_text(".mh-lead")
    d["flow"] = page.inner_text(".flow-strip")
    d["overflow_desktop"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    page.screenshot(path=f"{OUT}/copy-01-desktop-hero-1440.png")

    # 데모: 사람이 직접
    page.click("[data-demo='tax']")
    page.wait_for_timeout(350)
    d["demo_title"] = page.inner_text("#demoTitle")
    d["demo_chat_person"] = page.inner_text("#demoChat")
    d["demo_by_person_pressed"] = page.get_attribute("#demoBy button[data-by='person']", "aria-pressed")
    page.screenshot(path=f"{OUT}/copy-02-desktop-demo-person-1440.png")
    # 데모: AI 비서
    page.click("#demoBy button[data-by='ai']")
    page.wait_for_timeout(250)
    d["demo_chat_ai"] = page.inner_text("#demoChat")
    d["demo_by_ai_pressed"] = page.get_attribute("#demoBy button[data-by='ai']", "aria-pressed")
    d["demo_by_person_pressed2"] = page.get_attribute("#demoBy button[data-by='person']", "aria-pressed")
    page.screenshot(path=f"{OUT}/copy-03-desktop-demo-ai-1440.png")
    page.click("#demoClose")
    page.wait_for_timeout(200)

    # 미리보기 배지
    page.locator("#preview").scroll_into_view_if_needed()
    page.fill("#twinKnow", "소규모 사업자의 지방세 신고 전 점검. 점검표만 만듭니다.")
    page.check("#twinBillChoice input[value='time']")
    page.fill("#twinPrice", "3,000원")
    page.click("#twinForm button[type=submit]")
    page.wait_for_timeout(250)
    d["preview"] = page.inner_text("#twinPreview")

    # 어떻게 돈이 되나?
    page.click(".nav-links a[data-nav='money']")
    page.wait_for_timeout(450)
    d["money_head"] = page.inner_text(".page-head")
    d["cmp_rows"] = page.inner_text(".cmp")
    d["money_overflow"] = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    page.screenshot(path=f"{OUT}/copy-04-desktop-money-1440.png")
    ctx.close()

    # 모바일 390
    ctx2 = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True)
    m = ctx2.new_page()
    merrs = []
    m.on("pageerror", lambda e: merrs.append(str(e)[:200]))
    m.goto(BASE, wait_until="networkidle", timeout=30000)
    d["m_overflow"] = m.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    m.screenshot(path=f"{OUT}/copy-05-mobile-hero-390.png")
    m.click("[data-demo='trade']")
    m.wait_for_timeout(400)
    d["m_demo_visible"] = m.is_visible("#demoSheet")
    m.screenshot(path=f"{OUT}/copy-06-mobile-demo-person-390.png")
    m.click("#demoBy button[data-by='ai']")
    m.wait_for_timeout(250)
    m.screenshot(path=f"{OUT}/copy-07-mobile-demo-ai-390.png")
    d["m_demo_by_ai"] = m.get_attribute("#demoBy button[data-by='ai']", "aria-pressed")
    d["m_demo_overflow"] = m.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    ctx2.close()
    b.close()

d["console_errors"] = errs
d["mobile_pageerrors"] = merrs
print(json.dumps(d, ensure_ascii=False, indent=2))
