import asyncio, threading, http.server, socketserver, functools, json, sys

ROOT = "/workspace/work/pro-aidodo"
PORT = 8188

def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    httpd.daemon_threads = True
    httpd.serve_forever()

threading.Thread(target=serve, daemon=True).start()

from playwright.async_api import async_playwright

OUT = {}
LANGS = ["ko", "en", "ja", "vi", "zh"]
HANGUL = __import__("re").compile(r"[\uAC00-\uD7A3]")

async def run(browser, w, h, lang, chat=False):
    key = f"{w}-{lang}"
    info = {"w": w, "lang": lang, "errs": []}
    ctx = await browser.new_context(viewport={"width": w, "height": h}, locale="ko-KR" if lang == "ko" else lang)
    page = await ctx.new_page()
    page.on("console", lambda m: info["errs"].append(["console:" + m.type, m.text[:200]]) if m.type == "error" else None)
    page.on("pageerror", lambda e: info["errs"].append(["pageerror", str(e)[:200]]))
    page.on("requestfailed", lambda r: info["errs"].append(["reqfail", r.url[:140] + " " + str(r.failure)]))
    await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang={lang}", wait_until="domcontentloaded")
    await page.wait_for_timeout(1600)

    # ☰ 메뉴
    await page.click("#sideToggle")
    await page.wait_for_timeout(320)
    info["menuGreat"] = await page.evaluate("!!document.querySelector('.side-nav a[href=\"#amGreat\"]')")
    info["menuAmateurGone"] = await page.evaluate("!document.querySelector('.side-nav a[href=\"#amateur\"]')")
    info["menuPanc"] = await page.evaluate("!!document.querySelector('.side-nav a[href=\"#amPeople\"]')")
    info["menuTexts"] = await page.evaluate("[].slice.call(document.querySelectorAll('.side-nav a .sl-t')).map(function(e){return e.textContent.trim();}).slice(0,8)")
    if w == 1440 and lang == "ko":
        await page.screenshot(path=f"{ROOT}/screenshots/great-{key}-menu.png")
    await page.click('.side-nav a[href="#amGreat"]')
    await page.wait_for_timeout(3200)

    info["viewVisible"] = await page.evaluate("!document.getElementById('view-amateur').hidden")
    info["greatCards"] = await page.evaluate("document.querySelectorAll('#greatGridCards .am-card.is-great').length")
    info["greatNames"] = await page.evaluate("[].slice.call(document.querySelectorAll('#greatGridCards .am-name')).map(function(e){return e.textContent.trim();})")
    info["greatFirst"] = info["greatNames"][0] if info["greatNames"] else ""
    info["tabs"] = await page.evaluate("[].slice.call(document.querySelectorAll('.am-tab')).map(function(b){return b.textContent.replace(/\\s+/g,' ').trim();})")
    info["activeTab"] = await page.evaluate("(document.querySelector('.am-tab[aria-selected=\"true\"]')||{}).textContent || ''")
    info["tierCards"] = await page.evaluate("document.querySelectorAll('.am-tier-card').length")
    info["overflow"] = await page.evaluate("() => {const de=document.documentElement;const wide=[].slice.call(document.querySelectorAll('#view-amateur *')).filter(function(e){return e.scrollWidth>de.clientWidth+2;}).slice(0,5).map(function(e){return e.tagName+'.'+String(e.className).slice(0,34);});return {doc:de.scrollWidth,win:de.clientWidth,wide:wide};}")
    info["title"] = await page.title()

    # 위인 카드 문구가 그 언어인지(한글 잔존 확인 — 카드 영역)
    info["cardHangul"] = await page.evaluate("""() => {
      const els = [].slice.call(document.querySelectorAll('#greatGridCards .am-name, #greatGridCards .am-loc, #greatGridCards .am-tagline, #greatGridCards .am-bio, #greatGridCards .am-quote, #amGreat .am-sec-head h2, #amGreat .am-sec-head p, #amGreat .am-mini, #amGreat .am-great-note'));
      return els.map(function(e){return e.textContent;}).filter(function(t){return /[\\uAC00-\\uD7A3]/.test(t);}).slice(0,4);
    }""")

    if w == 1440 or w == 390:
        await page.screenshot(path=f"{ROOT}/screenshots/great-{key}.png", full_page=(w == 390))

    # 판크 탭
    await page.click('.am-tab[data-am-tab="panc"]')
    await page.wait_for_timeout(3500)
    info["pancPanelShown"] = await page.evaluate("!document.getElementById('amPeople').hidden")
    info["greatPanelHidden"] = await page.evaluate("document.querySelector('[data-am-panel=\"great\"]').hidden")
    info["pancCards"] = await page.evaluate("document.querySelectorAll('#pancResults .am-card').length")
    info["pancCta"] = await page.evaluate("(document.querySelector('.am-fly-act a.btn-primary')||{}).textContent || ''")
    info["pancCtaHref"] = await page.evaluate("(document.querySelector('.am-fly-act a.btn-primary')||{}).href || ''")
    info["pancNote"] = await page.evaluate("(document.getElementById('pancIndexNote')||{}).textContent || ''")
    info["pancTierHangul"] = await page.evaluate("""() => {
      const els = [].slice.call(document.querySelectorAll('#amPeople .tc-k, #amPeople .tc-t, #amPeople .tc-d, #amPeople .tc-p, #amPeople .am-tier-note, #amPeople .am-fly-t, #amPeople .am-fly-d, #amPeople .am-fly-note, #amPeople .am-sec-head h2'));
      return els.map(function(e){return e.textContent;}).filter(function(t){return /[\\uAC00-\\uD7A3]/.test(t);}).slice(0,4);
    }""")
    if w == 1440 and lang == "ko":
        await page.screenshot(path=f"{ROOT}/screenshots/great-{key}-panc.png")
    if w == 390 and lang == "ko":
        await page.screenshot(path=f"{ROOT}/screenshots/great-{key}-panc-mobile.png", full_page=True)

    # 아마추어(가상 인물) 흔적 0
    info["fakeLeft"] = await page.evaluate("""() => {
      const t = document.body.innerText;
      const names = ['나트랑','성수동','유키','카미유','마커스','프래','루시아','제시','아마추어 10인','글로벌 아마추어'];
      return names.filter(function(n){return t.indexOf(n) >= 0;});
    }""")

    if chat:
        await page.click('.am-tab[data-am-tab="great"]')
        await page.wait_for_timeout(900)
        ids = await page.evaluate("(function(){return [].slice.call(document.querySelectorAll('#greatGridCards .am-card.is-great')).map(function(e){return e.getAttribute('data-great-card');});})()")
        info["greatIds"] = ids
        cid = ids[0] if lang == "ko" else (ids[4] if len(ids) > 4 else (ids[0] if ids else ''))
        info["chatPersona"] = cid
        await page.click(f'[data-great-open="{cid}"]')
        await page.wait_for_timeout(700)
        info["chatOpen"] = await page.evaluate("!document.getElementById('amChat').hidden")
        info["chatBadges"] = await page.evaluate("(document.getElementById('amChatBadges')||{}).textContent || ''")
        info["chatStarters"] = await page.evaluate("document.querySelectorAll('#amChatStarters .cs-chip').length")
        info["chatGreet"] = await page.evaluate("(document.querySelector('#amChatMsgs .bub')||{}).textContent || ''")
        q = "반대파를 설득해 새 제도를 정착시킨 비결은?" if lang == "ko" else "How do you define a vague problem?"
        await page.fill("#amChatInput", q)
        await page.click("#amChatSend")
        try:
            await page.wait_for_function("document.querySelectorAll('#amChatMsgs .consult-msg').length >= 3", timeout=30000)
        except Exception as e:
            info["chatWaitErr"] = str(e)[:120]
        await page.wait_for_timeout(600)
        info["chatMsgs"] = await page.evaluate("document.querySelectorAll('#amChatMsgs .consult-msg').length")
        info["chatReply"] = await page.evaluate("(function(){var m=document.querySelectorAll('#amChatMsgs .consult-msg .bub p');return m.length?m[m.length-1].textContent:'';})()")
        info["chatStatus"] = await page.evaluate("(document.getElementById('amChatStatus')||{}).textContent || ''")
        info["chatOverflow"] = await page.evaluate("() => {const de=document.documentElement;return {doc:de.scrollWidth,win:de.clientWidth};}")
        await page.screenshot(path=f"{ROOT}/screenshots/great-{key}-chat.png")
        # 추천 질문 칩으로 한 번 더
        if await page.evaluate("document.querySelectorAll('#amChatStarters .cs-chip').length"):
            await page.keyboard.press("Escape")
            await page.wait_for_timeout(300)
            await page.click(f'[data-great-open="{cid}"]')
            await page.wait_for_timeout(500)
            await page.click("#amChatStarters .cs-chip")
            try:
                await page.wait_for_function("document.querySelectorAll('#amChatMsgs .consult-msg').length >= 3", timeout=30000)
            except Exception:
                pass
            await page.wait_for_timeout(400)
            info["chipMsgs"] = await page.evaluate("document.querySelectorAll('#amChatMsgs .consult-msg').length")
            info["chipReply"] = await page.evaluate("(function(){var m=document.querySelectorAll('#amChatMsgs .consult-msg .bub p');return m.length?m[m.length-1].textContent:'';})()")

    info["errsCount"] = len(info["errs"])
    OUT[key] = info
    await ctx.close()

async def main():
    args = [a for a in sys.argv[1:]]
    widths = [int(a) for a in args if a.isdigit()] or [1440, 390]
    langs = [a for a in args if not a.isdigit()] or LANGS
    async with async_playwright() as p:
        browser = await p.chromium.launch(args=['--disable-web-security'])
        for w in widths:
            h = 900 if w >= 1000 else 844
            for lang in langs:
                try:
                    await run(browser, w, h, lang, chat=(lang in ("ko", "en")))
                except Exception as e:
                    OUT[f"{w}-{lang}"] = {"ERR": str(e)[:300]}
        await browser.close()

asyncio.run(main())
open("qa_great_out.json","w",encoding="utf-8").write(json.dumps(OUT, ensure_ascii=False, indent=1))
print("wrote qa_great_out.json", len(OUT))
