#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""라이브 검증 — pro.aidodo.kr (1440·390, KO·EN): 메뉴 구조 · 콘솔 에러 0 · 가로 넘침 0px · 스크린샷."""
import os, sys, json, time
from playwright.sync_api import sync_playwright
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = "https://pro.aidodo.kr/"
DL = "/workspace/downloads"
os.makedirs(DL, exist_ok=True)

OVF = """() => { const de=document.documentElement; const wide=[]; document.querySelectorAll('body *').forEach(el=>{ const r=el.getBoundingClientRect(); if(r.width>0 && (r.right>de.clientWidth+2||r.left<-2)){ let p=el, skip=false; while(p){ const cs=getComputedStyle(p); if(cs.position==='fixed'||cs.overflowX==='auto'||cs.overflowX==='scroll'||p.classList&&(p.classList.contains('side-drawer')||p.classList.contains('side-scrim'))){skip=true;break;} p=p.parentElement;} if(skip) return; wide.push(el.tagName.toLowerCase()+'.'+String(el.className||'').split(' ')[0]+' '+Math.round(r.left)+'..'+Math.round(r.right)); }}); return {sw:de.scrollWidth, cw:de.clientWidth, over: Math.max(0, de.scrollWidth-de.clientWidth), wide:wide.slice(0,8)}; }"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    out = {}
    for w, h in ((1440, 900), (390, 844)):
        ctx = b.new_context(viewport={"width": w, "height": h}, locale="ko-KR")
        pg = ctx.new_page()
        errors = []
        pg.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
        pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)[:200]))
        pg.goto(BASE, wait_until="networkidle", timeout=45000)
        pg.wait_for_timeout(1500)
        info = pg.evaluate("""() => ({
          title: document.title,
          h1: (document.querySelector('#view-market h1')||{}).textContent,
          menu: [...document.querySelectorAll('.side-nav .side-link')].map(a => (a.querySelector('.sl-t')||{}).textContent),
          headerCta: (document.querySelector('.hdr-join')||{}).textContent || '',
          gloss: [...document.querySelectorAll('.mh-gloss dt')].map(e=>e.textContent),
          cats: [...document.querySelectorAll('.cat-tab')].map(e=>e.textContent.trim()),
          cards: document.querySelectorAll('#mktGrid .mkt-card').length,
          live: document.querySelectorAll('#mktGrid .mkt-card.is-live').length,
          forms: document.querySelectorAll('form#applyForm').length,
          cache: (navigator.serviceWorker && navigator.serviceWorker.controller) ? 1 : 0
        })""")
        # filter an example-only field
        pg.click('.cat-tab[data-cat="tax"]'); pg.wait_for_timeout(350)
        info['catnote'] = pg.evaluate("() => { const e=document.getElementById('mktCatNone'); return e ? {hidden:e.hidden, text:e.textContent.trim()} : null }")
        pg.click('.cat-tab[data-cat="ax"]'); pg.wait_for_timeout(300)
        info['catnote_ax_hidden'] = pg.evaluate("document.getElementById('mktCatNone').hidden")
        pg.click('.cat-tab[data-cat="all"]'); pg.wait_for_timeout(300)
        info['ovf_home'] = pg.evaluate(OVF)
        pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(250)
        if w == 1440:
            pg.screenshot(path=os.path.join(DL, "pro-menu-clean-1440.png"))
        else:
            pg.screenshot(path=os.path.join(DL, "pro-menu-clean-390.png"))

        # open menu drawer screenshot (not required file) and check items count
        pg.click('#sideToggle'); pg.wait_for_timeout(450)
        info['drawer_open'] = pg.evaluate("document.getElementById('sideDrawer').classList.contains('is-open')")
        info['drawer_menu'] = pg.evaluate("[...document.querySelectorAll('.side-nav .side-slide, .side-nav .side-link')].length")
        pg.keyboard.press('Escape'); pg.wait_for_timeout(300)

        # apply view
        pg.goto(BASE + "#apply", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(900)
        info['apply'] = pg.evaluate("""() => ({view:(document.querySelector('.view[data-view]:not([hidden])')||{}).id,
          h1:(document.querySelector('#view-apply h1')||{}).textContent,
          kinds:[...document.querySelectorAll('#applyForm input[name=apKind]')].map(i=>i.value),
          who: document.querySelectorAll('#view-apply .who-card').length,
          form: !!document.getElementById('applyForm')})""")
        info['ovf_apply'] = pg.evaluate(OVF)
        # drawer view guest
        pg.goto(BASE + "#drawer", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(800)
        info['drawer'] = pg.evaluate("""() => ({locked: !document.getElementById('shelfLocked').hidden, bodyHidden: document.getElementById('shelfBody').hidden, demoBtns: document.querySelectorAll('#view-drawer [data-shelf-demo]').length, lockedText: document.getElementById('shelfLocked').innerText.slice(0,120)})""")
        # amateur
        pg.goto(BASE + "#amPeople", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(1500)
        info['amateur'] = pg.evaluate("""() => ({h1:(document.querySelector('#view-amateur h1')||{}).textContent,
           panels:[...document.querySelectorAll('#view-amateur [data-am-panel]')].map(e=>e.id+':'+(e.hidden?'hidden':'shown')),
           sep: (document.querySelector('.am-sep')||{}).textContent, greatBadges: document.querySelectorAll('#greatGridCards .am-badge.is-example').length})""")
        info['ovf_amateur'] = pg.evaluate(OVF)
        # guide / money
        pg.goto(BASE + "#guide", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(700)
        info['guide_head'] = pg.evaluate("(document.querySelector('#view-guide .guide-head')||{}).innerText")
        info['guide_fee'] = pg.evaluate("(document.getElementById('gd-fee')||{}).innerText.slice(0,400)")
        pg.goto(BASE + "#money", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(700)
        info['money_eyebrow'] = pg.evaluate("(document.querySelector('#view-money .eyebrow')||{}).textContent")
        info['money_ovf'] = pg.evaluate(OVF)
        info['console_errors'] = errors[:12]
        out[f"{w}_ko"] = info
        ctx.close()

    # EN checks (1440)
    ctx = b.new_context(viewport={"width": 1440, "height": 900}, locale="ko-KR")
    pg = ctx.new_page()
    errors = []
    pg.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append("pageerror: " + str(e)[:200]))
    pg.goto(BASE + "?lang=en", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(1500)
    en = pg.evaluate("""() => ({lang: document.documentElement.lang, title: document.title,
      h1: (document.querySelector('#view-market h1')||{}).textContent,
      menu: [...document.querySelectorAll('.side-nav .side-link')].map(a => (a.querySelector('.sl-t')||{}).textContent),
      gloss: [...document.querySelectorAll('.mh-gloss dt')].map(e=>e.textContent)})""")
    # hangul leftovers visible on home
    en['hangul_home'] = pg.evaluate("""() => { const out=[]; const it=document.createTreeWalker(document.getElementById('view-market'),NodeFilter.SHOW_TEXT,null); let n; while((n=it.nextNode())){const p=n.parentNode; if(!p) continue; const tag=p.nodeName; if(tag==='SCRIPT'||tag==='STYLE') continue; if(/[\\uac00-\\ud7a3]/.test(n.nodeValue)){const t=n.nodeValue.replace(/\\s+/g,' ').trim(); if(t) out.push(t.slice(0,60));}} return out; }""")
    en['ovf_home'] = pg.evaluate(OVF)
    pg.click('.cat-tab[data-cat="tax"]'); pg.wait_for_timeout(350)
    en['catnote'] = pg.evaluate("() => { const e=document.getElementById('mktCatNone'); return e && !e.hidden ? e.textContent.trim() : null }")
    pg.click('.cat-tab[data-cat="all"]'); pg.wait_for_timeout(300)
    pg.evaluate("window.scrollTo(0,0)"); pg.wait_for_timeout(250)
    pg.screenshot(path=os.path.join(DL, "pro-menu-clean-1440-en.png"))
    pg.goto(BASE + "?lang=en#apply", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(900)
    en['apply_h1'] = pg.evaluate("(document.querySelector('#view-apply h1')||{}).textContent")
    en['apply_hangul'] = pg.evaluate("""() => { const out=[]; const it=document.createTreeWalker(document.getElementById('view-apply'),NodeFilter.SHOW_TEXT,null); let n; while((n=it.nextNode())){const p=n.parentNode; if(!p) continue; const tag=p.nodeName; if(tag==='SCRIPT'||tag==='STYLE'||tag==='TEXTAREA') continue; if(/[\\uac00-\\ud7a3]/.test(n.nodeValue)){const t=n.nodeValue.replace(/\\s+/g,' ').trim(); if(t) out.push(t.slice(0,60));}} return out.slice(0,10); }""")
    en['ovf_apply'] = pg.evaluate(OVF)
    en['console_errors'] = errors[:12]
    out['en_1440'] = en
    ctx.close()

    # EN 390 overflow
    ctx = b.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR")
    pg = ctx.new_page()
    pg.goto(BASE + "?lang=en", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(1200)
    out['en_390'] = {"ovf_home": pg.evaluate(OVF)}
    pg.goto(BASE + "?lang=en#apply", wait_until="networkidle", timeout=45000); pg.wait_for_timeout(800)
    out['en_390']['ovf_apply'] = pg.evaluate(OVF)
    ctx.close()
    b.close()
    io_json = json.dumps(out, ensure_ascii=False, indent=1)
    open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'live_report.json'), 'w', encoding='utf-8').write(io_json)
    print(io_json)
