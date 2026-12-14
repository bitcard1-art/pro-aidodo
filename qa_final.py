import asyncio, threading, http.server, socketserver, functools, json
ROOT = "/workspace/work/pro-aidodo"; PORT = 8161
def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", PORT), h); s.daemon_threads=True; s.serve_forever()
threading.Thread(target=serve, daemon=True).start()
from playwright.async_api import async_playwright

async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox","--disable-web-security"])
        page = await b.new_page(viewport={"width":390,"height":844})
        errs=[]
        page.on("pageerror", lambda e: errs.append(str(e)[:150]))
        page.on("console", lambda m: errs.append("console:"+m.text[:150]) if m.type=="error" else None)
        await page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="domcontentloaded")
        await page.wait_for_timeout(1500)
        out["sheetAttr0"] = await page.evaluate("document.body.hasAttribute('data-sheet')")
        await page.evaluate("location.hash='amateur'")
        await page.wait_for_timeout(3000)
        out["note"] = await page.evaluate("document.querySelectorAll('#amPeople .am-status')[1] ? document.querySelectorAll('#amPeople .am-status')[1].textContent.slice(0,50) : ''")
        await page.click("#amGridCards [data-am-open]")
        await page.wait_for_timeout(700)
        out["sheetAttr1"] = await page.evaluate("document.body.getAttribute('data-sheet')")
        out["csHidden"] = await page.evaluate("(()=>{const h=document.querySelector('[data-aidodo-cs]');return h?getComputedStyle(h).display:'none';})()")
        await page.screenshot(path="/workspace/work/pro-aidodo/screenshots/final-390-amchat.png")
        await page.click("#amChatClose")
        await page.wait_for_timeout(300)
        out["sheetAttr2"] = await page.evaluate("document.body.hasAttribute('data-sheet')")
        # 가족 설문 → 대화 (실 API)
        await page.evaluate("location.hash='drawer'")
        await page.wait_for_timeout(600)
        await page.click("#view-drawer [data-shelf-demo]")
        await page.wait_for_timeout(400)
        await page.click("#shelfBody [data-fam-new]")
        await page.wait_for_timeout(500)
        await page.screenshot(path="/workspace/work/pro-aidodo/screenshots/final-390-survey.png")
        for fid,val in [("famRelation","아들"),("famName","아들 준호"),("famBirthday","1995-09-12"),("famHome","서울"),("famCallsMe","아빠"),("famTone","밝고 장난기 있는 말투"),("famHabits","아빠 뭐 해"),("famCharacter","낙천적이고 웃음이 많음"),("famLikes","축구, 라면"),("famWorries","회사 일"),("famMemory","새벽에 같이 축구 보던 것"),("famRules","훈계하지 말 것")]:
            await page.fill("#"+fid,val)
        await page.click("#famSave")
        await page.wait_for_timeout(800)
        await page.fill("#fchatInput","아들아, 요즘 어떻게 지내?")
        await page.click("#fchatSend")
        await page.wait_for_timeout(12000)
        out["familyReply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#fchatMsgs .bub p')).map(e=>e.textContent).slice(-1)[0].slice(0,160)")
        await page.screenshot(path="/workspace/work/pro-aidodo/screenshots/final-390-famchat.png")
        await page.click("#fchatX")
        await page.wait_for_timeout(300)
        # 반려동물
        await page.click("#shelfBody [data-fam-new]")
        await page.wait_for_timeout(500)
        await page.click('[data-fam-kind="pet"]')
        await page.wait_for_timeout(300)
        for fid,val in [("petName","보리"),("petSpecies","고양이 · 코리안숏헤어"),("petAge","2018~2025 · 7년"),("petSnacks","츄르"),("petPlay","레이저 포인터"),("petQuirk","이불 속에 숨기"),("petSounds","갸르릉"),("petCharacter","도도함"),("petMemory","겨울 이불 속에서 잠들던 것"),("petMessage","고마웠어")]:
            await page.fill("#"+fid,val)
        await page.screenshot(path="/workspace/work/pro-aidodo/screenshots/final-390-petsurvey.png")
        await page.click("#famSave")
        await page.wait_for_timeout(800)
        out["petNameShown"] = await page.evaluate("document.getElementById('fchatName').textContent")
        await page.fill("#fchatInput","보리야, 잘 지냈어?")
        await page.click("#fchatSend")
        await page.wait_for_timeout(12000)
        out["petReply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#fchatMsgs .bub p')).map(e=>e.textContent).slice(-1)[0].slice(0,160)")
        out["overflow"] = await page.evaluate("({doc:document.documentElement.scrollWidth,win:document.documentElement.clientWidth})")
        out["errs"]=errs[:6]
        await b.close()
    print("RESULT "+json.dumps(out, ensure_ascii=False, indent=1))
asyncio.run(main())
