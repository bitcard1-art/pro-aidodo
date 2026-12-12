#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""사이드 메뉴 추가 검증: 반복 열기/닫기 · 배경 inert · 키보드(Enter/Tab/Esc) · 뒤로가기."""
import http.server, io, json, os, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = 8812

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

STATE = """() => {
  const d = document.getElementById('sideDrawer');
  const m = document.querySelector('main#top');
  const h = document.querySelector('.site-header');
  return {
    open: d.classList.contains('is-open'),
    a11y: d.getAttribute('aria-hidden'),
    role: d.getAttribute('role'),
    modal: d.getAttribute('aria-modal'),
    mainInert: m.hasAttribute('inert'),
    headerInert: h.hasAttribute('inert'),
    focus: (document.activeElement && (document.activeElement.id || document.activeElement.className || document.activeElement.tagName)) + '',
    bodyOverflow: document.body.style.overflow,
    hash: location.hash,
    view: (document.querySelector('.view[data-view]:not([hidden])') || {}).id
  };
}"""

rep = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)[:160]))
    pg.on("console", lambda m: errs.append(m.text[:160]) if m.type == "error" else None)
    pg.goto(BASE + "?lang=ko", wait_until="networkidle")
    pg.wait_for_timeout(400)

    rep["initial"] = pg.evaluate(STATE)

    # 키보드로 열기
    pg.focus("#sideToggle")
    pg.keyboard.press("Enter")
    pg.wait_for_timeout(450)
    rep["kbd_open"] = pg.evaluate(STATE)

    # Tab 트랩: 마지막 항목에서 Tab → 첫 항목
    for _ in range(7):
        pg.keyboard.press("Tab")
        pg.wait_for_timeout(60)
    rep["tab_end"] = pg.evaluate(STATE)
    pg.keyboard.press("Tab")
    pg.wait_for_timeout(120)
    rep["tab_wrap"] = pg.evaluate(STATE)

    # ESC
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(450)
    rep["kbd_close"] = pg.evaluate(STATE)

    # 3회 반복 열기/닫기 (inert 잔류 여부)
    for _ in range(3):
        pg.click("#sideToggle")
        pg.wait_for_timeout(380)
        pg.click("#sideClose")
        pg.wait_for_timeout(380)
    rep["repeat"] = pg.evaluate(STATE)

    # 열린 상태에서 링크 이동 → 뒤로가기
    pg.click("#sideToggle"); pg.wait_for_timeout(380)
    pg.click('.side-nav a[data-nav="money"]'); pg.wait_for_timeout(600)
    rep["navigate"] = pg.evaluate(STATE)
    pg.go_back(); pg.wait_for_timeout(600)
    rep["back"] = pg.evaluate(STATE)

    # 상단 브랜드 클릭 → 마켓 첫 화면
    pg.click(".nav-inner .brand"); pg.wait_for_timeout(500)
    rep["brand"] = pg.evaluate(STATE)

    # PWA 매니페스트·서비스워커 응답
    rep["http"] = {}
    for u in ("/", "/manifest.webmanifest", "/sw.js", "/assets/site.css", "/assets/lang/en.js", "/llms.txt"):
        r = ctx.request.get(BASE.rstrip("/") + u)
        rep["http"][u] = r.status
    rep["errors"] = errs[:6]
    ctx.close()
    b.close()

print(json.dumps(rep, ensure_ascii=False, indent=1))
io.open("tools/side_report_extra.json", "w", encoding="utf-8").write(json.dumps(rep, ensure_ascii=False, indent=1))
