#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""로컬 검증 — 화면 전환, 필터 빈 분야 안내, 통합 신청서, 내 서랍 잠금, 콘솔/넘침."""
import http.server, socketserver, threading, time, os, sys, json
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PORT = 8812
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
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR")
    pg = ctx.new_page()
    perrs = []
    pg.on("pageerror", lambda e: perrs.append("pageerror: " + str(e)[:300]))
    pg.goto(BASE, wait_until="domcontentloaded")
    pg.wait_for_timeout(1200)

    def info(tag):
        d = pg.evaluate("""() => ({
          view: (document.querySelector('.view[data-view]:not([hidden])')||{}).id,
          h1: (document.querySelector('.view[data-view]:not([hidden]) h1')||{}).textContent,
          title: document.title,
          sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
          catnote: (()=>{const e=document.getElementById('mktCatNone'); return e ? {hidden:e.hidden, text:e.textContent.slice(0,80)} : null})()
        })""")
        print(tag, json.dumps(d, ensure_ascii=False))

    info("home")
    # category filter with no live expert
    pg.click('.cat-tab[data-cat="tax"]')
    pg.wait_for_timeout(300)
    info("tax")
    pg.click('.cat-tab[data-cat="ax"]')
    pg.wait_for_timeout(300)
    info("ax")
    pg.click('.cat-tab[data-cat="all"]')
    pg.wait_for_timeout(300)

    # menu items
    pg.click('#sideToggle'); pg.wait_for_timeout(400)
    items = pg.evaluate("() => [...document.querySelectorAll('.side-nav .side-link')].map(a => (a.querySelector('.sl-t')||{}).textContent + ' | ' + (a.querySelector('.sl-d')||{}).textContent + ' | ' + (a.getAttribute('href')||''))")
    print('MENU:'); [print('  ', x) for x in items]
    pg.screenshot(path=os.path.join(ROOT, 'screenshots', 'menu-clean-drawer.png'))

    # go apply via menu
    pg.click('.side-nav a[data-nav="apply"]'); pg.wait_for_timeout(500)
    info("apply")
    print('apply kinds visible:', pg.evaluate("() => [...document.querySelectorAll('#applyForm [data-ap-for]')].map(e=>e.getAttribute('data-ap-for')+':'+(e.hidden?'hidden':'shown'))"))
    pg.screenshot(path=os.path.join(ROOT, 'screenshots', 'menu-clean-apply-1440.png'), full_page=True)
    pg.click('#applyForm input[name="apKind"][value="package"]'); pg.wait_for_timeout(200)
    print('package kinds visible:', pg.evaluate("() => [...document.querySelectorAll('#applyForm [data-ap-for]')].map(e=>e.getAttribute('data-ap-for')+':'+(e.hidden?'hidden':'shown'))"), 'preview hidden:', pg.evaluate("document.getElementById('twinPreview').hidden"))
    pg.click('#applyForm input[name="apKind"][value="expert"]'); pg.wait_for_timeout(200)
    # preview button
    pg.fill('#twinKnow', '소규모 사업자 세무 점검 15년'); pg.fill('#twinPrice', '49,000원 (VAT 포함)'); pg.fill('#twinName', '홍길동 세무사')
    pg.click('#twinPreviewBtn'); pg.wait_for_timeout(200)
    print('preview has name:', pg.evaluate("document.getElementById('twinPreview').innerText.slice(0,120)"))

    # drawer view (not logged in)
    pg.click('#sideToggle'); pg.wait_for_timeout(300)
    pg.click('.side-nav a[data-nav="drawer"]'); pg.wait_for_timeout(500)
    info("drawer")
    print('drawer locked shown:', pg.evaluate("!document.getElementById('shelfLocked').hidden"), 'body hidden:', pg.evaluate("document.getElementById('shelfBody').hidden"), 'demo btn in drawer:', pg.evaluate("document.querySelectorAll('#view-drawer [data-shelf-demo]').length"))

    # amateur view
    pg.click('#sideToggle'); pg.wait_for_timeout(300)
    pg.click('.side-nav a[data-nav="amPeople"]'); pg.wait_for_timeout(900)
    info("amateur")
    print('amateur panels:', pg.evaluate("() => [...document.querySelectorAll('#view-amateur [data-am-panel]')].map(e=>e.id+':'+(e.hidden?'hidden':'shown'))"))
    pg.screenshot(path=os.path.join(ROOT, 'screenshots', 'menu-clean-amateur-1440.png'), full_page=True)

    # guide / money
    for h in ('guide', 'money', 'packages'):
        pg.goto(BASE + '#' + h, wait_until='domcontentloaded'); pg.wait_for_timeout(700); info(h)

    # old hash compat
    for h in ('who', 'preview', 'join-apply', 'amGreat'):
        pg.goto(BASE + '#' + h, wait_until='domcontentloaded'); pg.wait_for_timeout(500); info('old#' + h)

    # EN
    pg.goto(BASE + '?lang=en', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    hang = pg.evaluate("""() => { const out=[]; const it=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null); let n; while((n=it.nextNode())){const p=n.parentNode; if(!p) continue; const tag=p.nodeName; if(tag==='SCRIPT'||tag==='STYLE'||tag==='NOSCRIPT') continue; if(/[\\uac00-\\ud7a3]/.test(n.nodeValue)) { const t=n.nodeValue.replace(/\\s+/g,' ').trim(); if(t) out.push(t.slice(0,60)); }} return out.slice(0,40); }""")
    print('EN hangul leftovers:', len(hang), hang[:20])
    print('pageerrors:', perrs[:10])
    b.close()
