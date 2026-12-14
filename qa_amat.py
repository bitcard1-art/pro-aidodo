import asyncio, threading, http.server, socketserver, functools, json, traceback

ROOT = "/workspace/work/pro-aidodo"
PORT = 8137

def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.httpd = None
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    httpd.daemon_threads = True
    httpd.serve_forever()

threading.Thread(target=serve, daemon=True).start()

from playwright.async_api import async_playwright

LANG = None  # e.g. "en" for language runs

async def run_page(browser, w, h, lang=None):
    info = {}
    errs = []
    ctx = await browser.new_context(viewport={"width": w, "height": h}, locale="ko-KR")
    page = await ctx.new_page()
    page.on("console", lambda m: errs.append(["console:" + m.type, m.text[:240]]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errs.append(["pageerror", str(e)[:240]]))
    page.on("requestfailed", lambda r: errs.append(["reqfail", r.url[:160] + " " + str(r.failure)]))
    url = f"http://127.0.0.1:{PORT}/index.html" + (f"?lang={lang}" if lang else "")
    await page.goto(url, wait_until="domcontentloaded")
    await page.wait_for_timeout(1800)

    async def step(name, fn):
        try:
            await fn()
        except Exception as e:
            info[name + "_ERR"] = str(e)[:300]

    async def basics():
        info["cards"] = await page.evaluate("document.querySelectorAll('#mktGrid .mkt-card:not([hidden])').length")
        info["trackTabs"] = await page.evaluate("document.querySelectorAll('.track-tab').length")
        info["microStrip"] = await page.evaluate("document.querySelectorAll('.micro-strip').length")
        info["lifeCards"] = await page.evaluate("document.querySelectorAll('#mktGrid .mkt-card[data-cat=culture],#mktGrid .mkt-card[data-cat=daily],#mktGrid .mkt-card[data-cat=travel],#mktGrid .mkt-card[data-cat=globalmate],#mktGrid .mkt-card[data-cat=history],#mktGrid .mkt-card[data-cat=global]').length")
        info["lifeTabButtons"] = await page.evaluate("document.querySelectorAll('[data-track=life]').length")
        info["overflow"] = await page.evaluate("""() => {const de=document.documentElement;return {doc:de.scrollWidth,win:de.clientWidth};}""")
    await step("basics", basics)

    async def menu():
        await page.click("#sideToggle")
        await page.wait_for_timeout(350)
        info["menuAmateur"] = await page.evaluate("!!document.querySelector('.side-nav a[href=\"#amateur\"]')")
        info["menuPanc"] = await page.evaluate("!!document.querySelector('.side-nav a[href=\"#amPeople\"]')")
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-menu.png")
        await page.click('.side-nav a[href="#amateur"]')
        await page.wait_for_timeout(3000)
        info["amViewVisible"] = await page.evaluate("!document.getElementById('view-amateur').hidden")
        info["amCards"] = await page.evaluate("document.querySelectorAll('#amGridCards .am-card').length")
        info["amFirst"] = await page.evaluate("document.querySelector('#amGridCards .am-name') ? document.querySelector('#amGridCards .am-name').textContent : ''")
        info["pancCards"] = await page.evaluate("document.querySelectorAll('#pancResults .am-card').length")
        info["pancNote"] = await page.evaluate("document.getElementById('pancIndexNote').textContent")
        info["pancStatus"] = await page.evaluate("document.getElementById('pancStatus').textContent")
        info["amOverflow"] = await page.evaluate("""() => {const de=document.documentElement;const wide=[].slice.call(document.querySelectorAll('#view-amateur *')).filter(e=>e.scrollWidth>de.clientWidth+2).slice(0,4).map(e=>e.tagName+'.'+String(e.className).slice(0,30));return {doc:de.scrollWidth,win:de.clientWidth,wide};}""")
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-view.png", full_page=False)
    await step("menu", menu)

    async def amateur_chat():
        if not info.get("amCards"):
            return
        await page.click("#amGridCards .am-card [data-am-open]")
        await page.wait_for_timeout(700)
        info["chatOpen"] = await page.evaluate("!document.getElementById('amChat').hidden")
        info["chatName"] = await page.evaluate("document.getElementById('amChatName').textContent")
        info["chatGreet"] = await page.evaluate("document.querySelector('#amChatMsgs .bub p') ? document.querySelector('#amChatMsgs .bub p').textContent.slice(0,100) : ''")
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-chat.png")
        await page.fill("#amChatInput", "안녕! 나는 한국에서 왔어. 오늘 뭐 하고 있었어?")
        await page.click("#amChatSend")
        await page.wait_for_timeout(9000)
        info["chatReply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#amChatMsgs .bub p')).map(e=>e.textContent).slice(-1)[0].slice(0,180)")
        info["chatStatus"] = await page.evaluate("document.getElementById('amChatStatus').textContent")
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-chat2.png")
        await page.click("#amChatClose")
        await page.wait_for_timeout(300)
    await step("amateur_chat", amateur_chat)

    async def panc_chat():
        if not info.get("pancCards"):
            return
        await page.click("#pancResults .am-card [data-panc-open]")
        await page.wait_for_timeout(800)
        info["pancChatName"] = await page.evaluate("document.getElementById('amChatName').textContent")
        await page.fill("#amChatInput", "케이알시스에서 AX를 할 때 가장 먼저 바꾸는 업무는 무엇인가요?")
        await page.click("#amChatSend")
        await page.wait_for_timeout(18000)
        info["pancReply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#amChatMsgs .bub p')).map(e=>e.textContent).slice(-1)[0].slice(0,220)")
        info["pancChatStatus"] = await page.evaluate("document.getElementById('amChatStatus').textContent")
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-pancchat.png")
        await page.click("#amChatClose")
        await page.wait_for_timeout(300)
    await step("panc_chat", panc_chat)

    async def family():
        await page.evaluate("location.hash='drawer'")
        await page.wait_for_timeout(700)
        await page.click("#view-drawer [data-shelf-demo]")
        await page.wait_for_timeout(500)
        info["shelfOpen"] = await page.evaluate("!document.getElementById('shelfBody').hidden")
        if not info["shelfOpen"]:
            return
        await page.click("#shelfBody [data-fam-new]")
        await page.wait_for_timeout(600)
        info["famSheet"] = await page.evaluate("!document.getElementById('famSheet').hidden")
        info["famQ"] = await page.evaluate("[].slice.call(document.querySelectorAll('[data-fam-q=family]')).filter(e=>e.style.display!=='none').length")
        info["famQLabels"] = await page.evaluate("[].slice.call(document.querySelectorAll('[data-fam-q=family]')).map(e=>e.querySelector('.sv-t').textContent)")
        for fid, val in [("famRelation", "어머니"), ("famName", "어머니"), ("famBirthday", "1943-03-02"), ("famHome", "전북 익산"),
                         ("famCallsMe", "영도야"), ("famTone", "구수한 사투리, 다정한 존댓말"), ("famHabits", "밥은 먹었나"),
                         ("famCharacter", "부지런하고 검소함"), ("famLikes", "김치찌개, 아침 산책"), ("famWorries", "밥 챙겨 먹는지"),
                         ("famMemory", "여름 마당에서 부채질하며 수박 먹던 저녁"), ("famRules", "무겁게 훈계하지 말 것")]:
            await page.fill("#" + fid, val)
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-survey.png")
        await page.click("#famSave")
        await page.wait_for_timeout(900)
        info["famChat"] = await page.evaluate("!document.getElementById('famChat').hidden")
        info["famGreet"] = await page.evaluate("document.querySelector('#fchatMsgs .bub p') ? document.querySelector('#fchatMsgs .bub p').textContent.slice(0,120) : ''")
        await page.fill("#fchatInput", "엄마, 오늘 좀 힘들었어.")
        await page.click("#fchatSend")
        await page.wait_for_timeout(13000)
        info["famReply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#fchatMsgs .bub p')).map(e=>e.textContent).slice(-1)[0].slice(0,220)")
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-famchat.png")
        await page.click("#fchatX")
        await page.wait_for_timeout(300)
    await step("family", family)

    async def pet():
        await page.evaluate("document.getElementById('famChat').hidden=true;document.body.style.overflow='';")
        await page.wait_for_timeout(300)
        await page.click("#shelfBody [data-fam-new]")
        await page.wait_for_timeout(500)
        await page.click('[data-fam-kind="pet"]')
        await page.wait_for_timeout(400)
        info["petQ"] = await page.evaluate("[].slice.call(document.querySelectorAll('[data-fam-q=pet]')).filter(e=>e.style.display!=='none').length")
        for fid, val in [("petName", "콩이"), ("petSpecies", "강아지 · 말티즈"), ("petAge", "2012~2024 · 12년 함께"),
                         ("petSnacks", "닭가슴살"), ("petPlay", "공 던지기"), ("petQuirk", "현관에서 꼬리 흔들며 폴짝폴짝"),
                         ("petSounds", "낑낑, 멍멍"), ("petCharacter", "순둥이"), ("petMemory", "비 오는 날 진흙탕 산책"),
                         ("petMessage", "미안해, 그리고 고마워")]:
            await page.fill("#" + fid, val)
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-petsurvey.png")
        await page.click("#famSave")
        await page.wait_for_timeout(900)
        info["petChat"] = await page.evaluate("!document.getElementById('famChat').hidden")
        info["petChatName"] = await page.evaluate("document.getElementById('fchatName').textContent")
        await page.fill("#fchatInput", "콩이, 보고 싶어.")
        await page.click("#fchatSend")
        await page.wait_for_timeout(13000)
        info["petReply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#fchatMsgs .bub p')).map(e=>e.textContent).slice(-1)[0].slice(0,220)")
        await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/am-{w}{('-'+lang) if lang else ''}-petchat.png")
    await step("pet", pet)

    info["errors"] = errs[:12]
    await ctx.close()
    return info


async def main():
    out = {}
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=["--no-sandbox", "--disable-web-security"])
        for w, h in [(1440, 900), (390, 844)]:
            out[str(w)] = await run_page(browser, w, h)
        await browser.close()
    print("RESULT " + json.dumps(out, ensure_ascii=False, indent=1))

asyncio.run(main())
