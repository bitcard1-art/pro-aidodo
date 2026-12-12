#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""신청 폼 로컬 검증: 활동 유형 선택 → 전송 payload·요약 확인(실서버 호출은 가로채 가짜 응답)."""
import http.server, json, os, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
PORT = 8808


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
captured = {}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={"width": 1440, "height": 1000})
    page = ctx.new_page()
    errs = []
    page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)

    def handle(route):
        try:
            captured["body"] = json.loads(route.request.post_data or "{}")
        except Exception as e:
            captured["err"] = str(e)
        route.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"ok": True, "id": "TEST-LOCAL-1", "mail": {"confirmation": True}}))

    page.route("https://b2b-aidodo-api.onrender.com/**", handle)
    page.goto(BASE + "?lang=ko#apply", wait_until="networkidle", timeout=40000)
    page.wait_for_timeout(700)
    page.check("#productChoice input[value='p80']")
    page.check("#whoChoice input[value='person']")
    page.fill("#f_company", "이영도 도배·장판")
    page.fill("#f_name", "이영도")
    page.fill("#f_email", "test@example.com")
    page.fill("#f_phone", "010-0000-0000")
    page.fill("#f_task", "24평 아파트 도배·장판 견적 문의입니다. 철거 포함 여부와 자재 등급을 정하고 싶습니다.")
    page.check("#f_consent")
    page.click("#submitBtn")
    page.wait_for_timeout(1200)
    res = {}
    res["act_radios"] = page.locator("#proForm input[name='actType']").count()
    res["who_picked"] = page.eval_on_selector_all("#whoChoice label.is-picked .cl-t", "els => els.map(e => e.textContent.trim())")
    res["biz_hint"] = page.inner_text("#f_biz_hint")
    res["request_sent"] = "body" in captured
    body = captured.get("body", {})
    res["payload_role"] = body.get("role")
    res["payload_category"] = body.get("category")
    res["payload_message"] = body.get("message", "")
    res["result_visible"] = not page.locator("#applyResult").is_hidden()
    res["result_title"] = page.inner_text("#resultTitle") if res["result_visible"] else None
    res["summary"] = page.inner_text("#resultSummary") if res["result_visible"] else None
    res["errors"] = errs[:5]
    page.locator("#applyResult").scroll_into_view_if_needed()
    page.wait_for_timeout(300)
    page.screenshot(path=f"{OUT}/fs-16-desktop-apply-result-1440.png")

    # 면허·등록 전문가로 바꿨을 때 안내 문구
    page.check("#whoChoice input[value='license']")
    page.wait_for_timeout(200)
    res["biz_hint_license"] = page.inner_text("#f_biz_hint")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    b.close()
