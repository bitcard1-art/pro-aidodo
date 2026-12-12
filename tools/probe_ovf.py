#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import http.server, os, socketserver, threading, time, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = 8808
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Q); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start(); time.sleep(.3)
from playwright.sync_api import sync_playwright
LANG = sys.argv[1] if len(sys.argv) > 1 else 'ja'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell")
    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    pg = ctx.new_page()
    pg.goto(f"http://127.0.0.1:{PORT}/?lang={LANG}", wait_until="networkidle"); pg.wait_for_timeout(400)
    print(pg.evaluate("""() => {
      const wide = [];
      document.querySelectorAll('body *').forEach(el => {
        const w = el.getBoundingClientRect().width;
        if (w > 391) wide.push(el.tagName + '.' + (el.className||'').toString().split(' ')[0] + ' w=' + Math.round(w) + ' ovx=' + getComputedStyle(el).overflowX + ' l=' + Math.round(el.getBoundingClientRect().left));
      });
      const h = document.querySelector('h1');
      const hs = [...document.querySelectorAll('h1')].map(e => ({w: Math.round(e.getBoundingClientRect().width), txt: (e.textContent||'').slice(0,40), par: e.parentElement ? e.parentElement.className : '', vis: getComputedStyle(e).display}));
      return {doc: document.documentElement.scrollWidth, body: document.body.scrollWidth, wide: wide.slice(0, 6), heads: hs};
    }"""))
    b.close()
