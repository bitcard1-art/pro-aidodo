#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import http.server, os, socketserver, sys, threading, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = 8815
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Q); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(.3)
from playwright.sync_api import sync_playwright
URL = sys.argv[1] if len(sys.argv) > 1 else "?lang=en"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell")
    ctx = b.new_context(viewport={"width": 1280, "height": 900})
    pg = ctx.new_page()
    reqs, errs, resp = [], [], []
    pg.on("request", lambda r: reqs.append(r.url.split('/')[-1]) if '/assets/lang/' in r.url else None)
    pg.on("console", lambda m: errs.append(m.type + ':' + m.text[:160]))
    pg.on("response", lambda r: resp.append((r.status, r.url.split('/')[-1])) if 'lang' in r.url or r.status >= 400 else None)
    pg.goto(f"http://127.0.0.1:{PORT}/{URL}", wait_until="networkidle"); pg.wait_for_timeout(600)
    print("langfiles:", reqs, "| resp:", resp)
    print("console:", errs[:6])
    print("lang attr:", pg.evaluate("document.documentElement.lang"),
          "| dict keys:", pg.evaluate("Object.keys((window.AIDODO_I18N||{}).en||{}).length"))
    print(pg.inner_text("h1")[:120])
    b.close()
