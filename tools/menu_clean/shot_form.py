#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import http.server, socketserver, threading, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PORT = 8814
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Q); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = f"http://127.0.0.1:{PORT}/"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    for w, h in ((1440, 900), (390, 844)):
        ctx = b.new_context(viewport={"width": w, "height": h}, locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(BASE + "#apply-form", wait_until="domcontentloaded"); pg.wait_for_timeout(1200)
        el = pg.query_selector("#apply-form")
        el.screenshot(path=os.path.join(ROOT, "screenshots", f"clean-{w}-form-expert.png"))
        # submit empty
        pg.click("#apSubmit"); pg.wait_for_timeout(300)
        print(w, "empty submit err:", pg.inner_text("#apErr"), "| invalid:", pg.evaluate("[...document.querySelectorAll('[aria-invalid]')].map(e=>e.id)"))
        pg.screenshot(path=os.path.join(ROOT, "screenshots", f"clean-{w}-form-err.png"))
        ctx.close()
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR")
    pg = ctx.new_page()
    pg.goto(BASE + "#apply-form", wait_until="domcontentloaded"); pg.wait_for_timeout(900)
    pg.click("input[name=apKind][value=package]"); pg.wait_for_timeout(200)
    pg.query_selector("#apply-form").screenshot(path=os.path.join(ROOT, "screenshots", "clean-1440-form-package.png"))
    ctx.close()
    b.close()
