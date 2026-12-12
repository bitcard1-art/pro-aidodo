#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""최종 스크린샷: 한국어/영어 데스크톱·모바일, 새 섹션·카드·데모·미리보기·신청 폼."""
import http.server, os, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
PORT = 8809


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
SHOTS = []


def shot(page, name):
    path = os.path.join(OUT, name)
    page.screenshot(path=path)
    SHOTS.append(path)
    return path


with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)

    # ---------- 데스크톱 한국어 ----------
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(BASE + "?lang=ko", wait_until="networkidle", timeout=40000)
    page.wait_for_timeout(900)
    shot(page, "fs-20-ko-hero-1440.png")

    page.locator("#mktGrid").scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    shot(page, "fs-21-ko-market-grid-1440.png")

    page.locator("#mktGrid .mkt-card").nth(8).scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    shot(page, "fs-22-ko-field-creative-cards-1440.png")

    page.locator("#who").scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    shot(page, "fs-23-ko-who-1440.png")
    page.locator("#who .who-legal").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    shot(page, "fs-24-ko-who-legal-1440.png")

    # 데모 (현장 시공)
    page.locator("button[data-demo='field']").first.scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.click("button[data-demo='field']")
    page.wait_for_timeout(700)
    shot(page, "fs-25-ko-demo-field-1440.png")
    page.click("#demoClose")
    page.wait_for_timeout(300)

    # 내 분신 미리보기 (면허 유형)
    page.locator("#preview").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    page.fill("#twinKnow", "24평 아파트 도배·장판. 12년 현장. 철거 포함 여부와 자재 등급만 정하면 됩니다.")
    page.fill("#twinPrice", "현장 방문 견적 3만 원")
    page.select_option("#twinCat", index=8)
    page.check("#twinWhoChoice input[value='license']")
    page.click("#twinForm button[type='submit']")
    page.wait_for_timeout(900)
    page.locator("#twinPreview").scroll_into_view_if_needed()
    page.wait_for_timeout(600)
    shot(page, "fs-26-ko-twin-preview-1440.png")

    # 어떻게 돈이 되나 — 입점 4단계 · 검증 4장
    page.goto(BASE + "?lang=ko#join", wait_until="networkidle", timeout=40000)
    page.wait_for_timeout(900)
    page.locator(".verify-steps").scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    shot(page, "fs-27-ko-join-verify-1440.png")

    # 신청 폼 — 활동 유형
    page.goto(BASE + "?lang=ko#apply", wait_until="networkidle", timeout=40000)
    page.wait_for_timeout(900)
    page.check("#whoChoice input[value='person']")
    page.wait_for_timeout(300)
    page.locator("#whoChoice").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    shot(page, "fs-28-ko-apply-activity-1440.png")
    page.locator("#f_biz").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    shot(page, "fs-29-ko-apply-biz-hint-1440.png")
    ctx.close()

    # ---------- 데스크톱 영어 ----------
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(BASE + "?lang=en", wait_until="networkidle", timeout=40000)
    page.wait_for_timeout(900)
    shot(page, "fs-20en-hero-1440.png")
    page.locator("#who").scroll_into_view_if_needed()
    page.wait_for_timeout(500)
    shot(page, "fs-23en-who-1440.png")
    ctx.close()

    # ---------- 모바일 한국어 ----------
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    page.goto(BASE + "?lang=ko", wait_until="networkidle", timeout=40000)
    page.wait_for_timeout(900)
    shot(page, "fs-30-mo-hero-390.png")
    page.locator(".mkt-section").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    shot(page, "fs-31-mo-market-390.png")
    page.click(".side-toggle")
    page.wait_for_timeout(500)
    shot(page, "fs-32-mo-drawer-390.png")
    page.click(".side-nav a[data-nav='who']")
    page.wait_for_timeout(900)
    shot(page, "fs-33-mo-who-390.png")
    page.locator("#who .who-legal").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    shot(page, "fs-34-mo-who-legal-390.png")
    page.locator("button[data-demo='field']").first.scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.click("button[data-demo='field']")
    page.wait_for_timeout(700)
    shot(page, "fs-35-mo-demo-field-390.png")
    page.click("#demoClose")
    page.wait_for_timeout(300)
    page.click(".side-toggle")
    page.wait_for_timeout(400)
    page.click(".side-nav a[data-nav='packages']")
    page.wait_for_timeout(800)
    page.check("#whoChoice input[value='person']")
    page.locator("#whoChoice").scroll_into_view_if_needed()
    page.wait_for_timeout(400)
    shot(page, "fs-36-mo-apply-activity-390.png")
    shot(page, "fs-37-mo-apply-activity2-390.png")
    ctx.close()
    b.close()

for s in SHOTS:
    print(s)
