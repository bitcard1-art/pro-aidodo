#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""한 언어의 각 뷰 텍스트를 덤프해 문장 연결을 눈으로 확인."""
import http.server, os, socketserver, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = 8811
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Q); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(.3)
from playwright.sync_api import sync_playwright
LANG = sys.argv[1] if len(sys.argv) > 1 else 'en'
VIEW = sys.argv[2] if len(sys.argv) > 2 else 'money'
SEL = {'money': '#view-money', 'market': '#view-market', 'packages': '#view-packages'}[VIEW]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell")
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    pg.goto(f"http://127.0.0.1:{PORT}/?lang={LANG}#{VIEW}", wait_until="networkidle"); pg.wait_for_timeout(400)
    txt = pg.inner_text(SEL)
    print('\n'.join([l.strip() for l in txt.split('\n') if l.strip()]))
    b.close()
