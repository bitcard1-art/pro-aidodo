import asyncio, threading, http.server, socketserver, functools, sys, json

ROOT = "/workspace/work/pro-aidodo"
PORT = 8205

def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    httpd.daemon_threads = True
    httpd.serve_forever()

threading.Thread(target=serve, daemon=True).start()
from playwright.async_api import async_playwright

async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR")
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)[:160]))
        await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang=ko", wait_until="domcontentloaded")
        await page.wait_for_timeout(1800)

        # 1. 검색
        await page.fill("#mktSearch", "지방세")
        await page.wait_for_timeout(450)
        out["searchCount"] = await page.evaluate("document.getElementById('mktCount').textContent")
        out["searchVisible"] = await page.evaluate("[].slice.call(document.querySelectorAll('#mktGrid .mkt-card')).filter(function(c){return !c.hidden;}).map(function(c){return c.querySelector('h3').textContent;})")
        out["searchNote"] = await page.evaluate("document.getElementById('mktQueryNote').textContent")

        # 2. 초기화 + 칩 필터
        await page.fill("#mktSearch", "")
        await page.dispatch_event("#mktSearch", "input")
        await page.wait_for_timeout(400)
        await page.click('.hm-chips .cat-tab[data-cat="tax"]')
        await page.wait_for_timeout(350)
        out["chipCount"] = await page.evaluate("document.getElementById('mktCount').textContent")
        out["chipNote"] = await page.evaluate("document.getElementById('mktQueryNote').textContent")
        await page.click('.hm-chips .cat-tab[data-cat="all"]')
        await page.wait_for_timeout(250)

        # 3. 예시 카드 대화하기 → 데모 시트
        await page.click('#mktGrid .mkt-card[data-cat="tax"] .btn')
        await page.wait_for_timeout(500)
        out["demoOpen"] = await page.evaluate("!document.getElementById('demoSheet').hidden")
        out["authSheetOpen"] = await page.evaluate("!document.getElementById('authSheet').hidden")
        out["sheetForDemo"] = await page.evaluate("document.body.getAttribute('data-sheet')")
        # 열린 시트 닫기
        await page.evaluate("(function(){var a=document.getElementById('authSheet'); if(a && !a.hidden){var b=document.getElementById('authClose'); if(b) b.click();} var d=document.getElementById('demoSheet'); if(d && !d.hidden){var x=d.querySelector('.demo-x,#demoClose,[data-demo-close]'); if(x) x.click();}})()")
        await page.wait_for_timeout(500)

        # 4. 메뉴 이동
        navs = {}
        for key in ["guide", "preview", "who", "money", "packages", "amGreat", "amPeople", "drawer", "market"]:
            await page.click("#sideToggle")
            await page.wait_for_timeout(350)
            await page.click(f'.side-nav a[data-nav="{key}"]')
            await page.wait_for_timeout(1300 if key in ("amGreat", "amPeople") else 500)
            navs[key] = await page.evaluate("location.hash + '|' + [].slice.call(document.querySelectorAll('main > section.view')).filter(function(s){return !s.hidden;}).map(function(s){return s.id;}).join(',')")
        out["navs"] = navs

        # 5. AI 상담원 버튼 (위젯 로드 여부 / 폴백)
        out["csWidget"] = await page.evaluate("!!(window.AIDODOCS && window.AIDODOCS.open)")
        await page.evaluate("location.hash='guide'")
        await page.wait_for_timeout(400)
        url_before = page.url
        await page.click('.gd-ask [data-cs-ask]')
        await page.wait_for_timeout(900)
        out["csAfterClick"] = await page.evaluate("(function(){try{return {url:location.href, csOpen:!!(document.querySelector('[data-aidodo-cs]') )};}catch(e){return {err:String(e)};}})()")
        out["csPanelShadow"] = await page.evaluate("""() => {
          const host = document.querySelector('[data-aidodo-cs]') || document.querySelector('div[style*="position: fixed"]');
          if (!host || !host.shadowRoot) return null;
          const p = host.shadowRoot.querySelector('.panel');
          return p ? p.className : 'no-panel';
        }""")
        out["urlChanged"] = page.url != url_before
        # 상담 위젯 닫기
        await page.evaluate("try{window.AIDODOCS && window.AIDODOCS.close()}catch(e){}")
        await page.wait_for_timeout(400)

        # 6. 가족 설문 (내 서랍 → 로그인 체험 → 설문 열기)
        await page.evaluate("location.hash='drawer'")
        await page.wait_for_timeout(500)
        await page.click('#shelfLocked [data-shelf-demo]')
        await page.wait_for_timeout(700)
        out["shelfUnlocked"] = await page.evaluate("!document.getElementById('shelfBody').hidden")
        famBtn = await page.query_selector('#famCreateBtn, #famAddBtn, [data-fam-new]')
        if famBtn:
            await famBtn.click()
            await page.wait_for_timeout(600)
        out["famSheet"] = await page.evaluate("(function(){var s=document.getElementById('famSheet')||document.querySelector('.sv-q'); return s? (s.hidden===false || s.offsetParent!==null) : false;})()")

        out["pageErrors"] = errs[:5]
        await ctx.close()
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=1))

asyncio.run(main())
