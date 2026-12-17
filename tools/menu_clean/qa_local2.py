#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""로컬 검증 2 — EN/JA 잔존 한국어 + 390 폭 넘침 + 뷰별 스크린샷."""
import http.server, socketserver, threading, os, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PORT = 8813
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Q); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = f"http://127.0.0.1:{PORT}/"
HANG = """() => { const out=[]; const it=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null); let n; while((n=it.nextNode())){const p=n.parentNode; if(!p) continue; const tag=p.nodeName; if(tag==='SCRIPT'||tag==='STYLE'||tag==='NOSCRIPT'||tag==='TEXTAREA') continue; if(/[\\uac00-\\ud7a3]/.test(n.nodeValue)) { const t=n.nodeValue.replace(/\\s+/g,' ').trim(); if(t) out.push(t.slice(0,70)); }}
  document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(el=>{['placeholder','aria-label','title'].forEach(a=>{const v=el.getAttribute(a); if(v&&/[\\uac00-\\ud7a3]/.test(v)) out.push(a+': '+v.slice(0,50));});});
  return out; }"""
OVF = """() => { const de=document.documentElement; const wide=[]; document.querySelectorAll('body *').forEach(el=>{ const r=el.getBoundingClientRect(); if(r.width>0 && (r.right>de.clientWidth+2||r.left<-2)){ const cs=getComputedStyle(el); if(cs.position==='fixed'||cs.overflowX==='auto'||cs.overflowX==='scroll') return; wide.push(el.tagName.toLowerCase()+'.'+String(el.className||'').split(' ')[0]+' '+Math.round(r.left)+'..'+Math.round(r.right)); }}); return {sw:de.scrollWidth, cw:de.clientWidth, wide:wide.slice(0,8)}; }"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    for lang in ('en', 'ja', 'vi', 'zh'):
        ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR")
        pg = ctx.new_page()
        pg.goto(BASE + f'?lang={lang}', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
        for h in ('market', 'apply', 'amPeople', 'guide', 'money', 'packages', 'drawer'):
            pg.goto(BASE + f'?lang={lang}#{h}', wait_until='domcontentloaded'); pg.wait_for_timeout(700)
            hang = pg.evaluate(HANG)
            if hang: print(lang, h, 'HANG', len(hang), hang[:6])
        print(lang, 'checked')
        ctx.close()
    # 390 width checks (KO)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR")
    pg = ctx.new_page()
    for h in ('market', 'apply', 'amPeople', 'drawer', 'guide', 'money', 'packages'):
        pg.goto(BASE + f'#{h}', wait_until='domcontentloaded'); pg.wait_for_timeout(700)
        o = pg.evaluate(OVF)
        print('390', h, o)
        if h in ('market', 'apply', 'amPeople'):
            pg.screenshot(path=os.path.join(ROOT, 'screenshots', f'clean-390-{h}.png'), full_page=False)
    ctx.close()
    # 1440 screenshots
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR")
    pg = ctx.new_page()
    for h in ('market', 'apply', 'amPeople'):
        pg.goto(BASE + f'#{h}', wait_until='domcontentloaded'); pg.wait_for_timeout(800)
        pg.screenshot(path=os.path.join(ROOT, 'screenshots', f'clean-1440-{h}.png'), full_page=False)
    ctx.close()
    b.close()
