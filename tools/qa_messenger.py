import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, threading, http.server, socketserver, functools, json
from playwright.async_api import async_playwright
ROOT = "/workspace/work/pro-aidodo"; PORT = 8182
OUT = os.path.join(ROOT, "screenshots")
TAGP = "msg"
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
TAG = os.environ.get("TAG", TAGP)

def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", PORT), h); s.daemon_threads = True; s.serve_forever()
threading.Thread(target=serve, daemon=True).start()

EXPERT = {"id": "e1", "slug": "lino", "displayName": "작가 리노(Lino) · 이영도", "roleTitle": "AX 경영진단 · 케이알시스 창업자·의장",
          "category": "ax", "categoryLabel": "AX · 경영진단", "bio": "업무 하나를 네 쪽 진단서로 쪼개는 AI 분신입니다.",
          "summary": "4쪽 AX 경영진단 리포트", "verifyType": "business", "verifyLabel": "사업자 인증",
          "rateMode": "time", "rateModeLabel": "시간 단위(10분)", "rateUnitLabel": "10분", "rateAmount": 0,
          "rateText": "상담 무료", "currency": "KRW", "live": True}
GREATS = {"ok": True, "count": 2, "personas": [
    {"id": "sejong", "emoji": "👑", "name": "세종대왕", "era": "1397–1450 · 조선", "role": "조선 제4대 왕 · 훈민정음 창제",
     "tagline": "백성이 스스로 읽고 쓰는 세상을 만들려 한 왕",
     "bio": "한글을 만들고 집현전에서 젊은 학자들과 토론했습니다.",
     "greet": "나는 세종이라 하오. 오늘은 무슨 일로 여기 앉았는가? 사람을 살리는 일이면 더 반갑겠소.",
     "quote": "사람마다 쉽게 익혀 날마다 쓰기에 편하게 하고자 할 따름이다",
     "worksTags": ["훈민정음", "집현전"]},
    {"id": "einstein", "emoji": "🧪", "name": "아인슈타인", "era": "1879–1955", "role": "이론물리학자",
     "tagline": "상상이 지식보다 중요하다고 믿은 사람", "bio": "상대성이론.",
     "greet": "안녕하세요. 호기심 하나로 시작해 봅시다.", "quote": "상상력이 지식보다 중요하다", "worksTags": ["상대성이론"]}]}
PANC = {"ok": True, "available": True, "count": 2, "indexed": 2, "cards": [
    {"id": "pro1", "displayName": "케이알시스", "title": "의장", "organization": "케이알시스(KRSYS)", "jobCategory": "IT",
     "region": "경기", "bio": "주식회사 케이알시스 의장입니다. AI 에이전트로 회사의 일하는 방식을 바꾸는 플랫폼을 만듭니다.",
     "specialtyTags": ["IT", "AX"], "cardUrl": "https://panc.krsys.net/c/pro1", "chatAvailable": True},
    {"id": "ama1", "displayName": "임진표", "title": "PM", "organization": "IT", "jobCategory": "", "region": "",
     "bio": "나는 다둥이 아빠야", "specialtyTags": [], "cardUrl": "https://panc.krsys.net/c/ama1", "chatAvailable": True}]}

async def route(r, req):
    u = req.url
    if "/v1/pro/experts" in u and req.method == "GET":
        return await r.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True, "count": 1, "experts": [EXPERT]}, ensure_ascii=False))
    if "/v1/pro/great/personas" in u:
        return await r.fulfill(status=200, content_type="application/json", body=json.dumps(GREATS, ensure_ascii=False))
    if "/v1/pro/panc/search" in u:
        return await r.fulfill(status=200, content_type="application/json", body=json.dumps(PANC, ensure_ascii=False))
    if "/v1/pro/consultations" in u and req.method == "POST" and u.rstrip("/").endswith("consultations"):
        return await r.fulfill(status=201, content_type="application/json", body=json.dumps({"ok": True, "token": "t1",
            "consultation": {"id": "c1", "startedAt": "2026-12-14T00:00:00.000Z", "rateMode": "time", "rateAmount": 0,
                             "currency": "KRW", "mode": "demo"},
            "expert": EXPERT, "messages": [{"role": "expert", "content": "안녕하세요. 리노의 AI 분신입니다."}], "notice": ""}, ensure_ascii=False))
    if "/v1/pro/consultations/c1/complete" in u:
        return await r.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True, "notice": "",
            "summary": {"elapsedSeconds": 42, "units": 1, "unitLabel": "10분", "unitPrice": 0, "currency": "KRW",
                        "grossAmount": 0, "billingStatus": "skipped", "billingNote": "free_consultation"}}, ensure_ascii=False))
    if "/v1/pro/consultations/c1/messages" in u:
        return await r.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True,
            "messages": [{"role": "expert", "content": "지금 견적서를 만드는 순서를 한 장으로 정리해 드릴게요. 한 달에 몇 건쯤 만드시나요?"}]}, ensure_ascii=False))
    if "/v1/pro/panc/ask" in u:
        return await r.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True, "sessionKey": "s1",
            "reply": "네, 케이알시스입니다. AX 경영진단은 4쪽 리포트로 24시간 안에 이메일로 드립니다. 회사 규모를 먼저 알려 주세요."}, ensure_ascii=False))
    if "/v1/pro/great/chat" in u or "/v1/pro/amateur/chat" in u:
        return await r.fulfill(status=200, content_type="application/json", body=json.dumps({"ok": True,
            "reply": "좋은 질문이오. 먼저 지금 결정해야 하는 한 가지를 적어 보시오. 나머지는 그다음에 정리하면 되오."}, ensure_ascii=False))
    return await r.continue_()

async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:160]))
        page.on("console", lambda m: errs.append("console: " + m.text[:120]) if m.type == "error" else None)
        await page.route("**/v1/pro/**", route)
        await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang=ko", wait_until="domcontentloaded")
        await page.wait_for_timeout(2500)
        await page.screenshot(path=f"{OUT}/{TAG}-00-home.png")

        async def metrics(name):
            return await page.evaluate("""(name)=>{
              const s=document.getElementById(name).querySelector('.consult-box,.fchat-box,.demo-box');
              const m=document.getElementById(name).querySelector('.consult-msgs,.fchat-msgs');
              const h=s.querySelector('.consult-head,.fchat-head'); const f=s.querySelector('.consult-form,.fchat-foot');
              const r=x=>x?Math.round(x.getBoundingClientRect().height):0;
              const vis=sel=>{const e=document.querySelector(sel);if(!e)return 'none-el';const c=getComputedStyle(e);return c.display==='none'?'hidden':Math.round(e.getBoundingClientRect().height);};
              return {box:r(s),head:r(h),msgs:r(m),form:r(f),pct:Math.round(r(m)/r(s)*100),
                meta:vis('#'+name+' .consult-meta'),hint:vis('#'+name+' .consult-hint'),fee:vis('#'+name+' .consult-fee'),
                timer:vis('#consultTimer'),start:vis('#'+name+' .consult-start'),actions:vis('#'+name+' .consult-actions'),
                tags:vis('#famChat .fchat-tags'),note:vis('#famChat .fchat-note'),
                widget:vis('[data-aidodo-cs]')};
            }""", name)

        # 목록 화면(성인·위인 / 판크) · 사이드 메뉴
        await page.evaluate("location.hash='amateur'"); await page.wait_for_timeout(1600)
        await page.screenshot(path=f"{OUT}/{TAG}-02-great-list.png")
        await page.click('[data-am-tab="panc"]'); await page.wait_for_timeout(1600)
        await page.screenshot(path=f"{OUT}/{TAG}-03-panc-list.png")
        await page.click("#sideToggle"); await page.wait_for_timeout(600)
        await page.screenshot(path=f"{OUT}/{TAG}-04-menu.png")
        out["menu"] = await page.evaluate("[].map.call(document.querySelectorAll('#sideDrawer .side-nav .sl-t'),e=>e.textContent)")
        await page.keyboard.press("Escape"); await page.wait_for_timeout(400)

        # 로그인 체험 켜기(대화는 로그인 회원만 열린다)
        await page.evaluate("location.hash='drawer'"); await page.wait_for_timeout(900)
        await page.click("#view-drawer [data-shelf-demo]"); await page.wait_for_timeout(600)
        # 1) 전문가(리노)
        await page.evaluate("location.hash='market'")
        await page.wait_for_timeout(1500)
        await page.click("#mktGrid .mkt-card.is-live [data-consult]")
        await page.wait_for_timeout(1200)
        await page.fill("#consultInput", "견적 작성을 매번 손으로 하는데 줄일 수 있을까요?")
        await page.click("#consultSend")
        await page.wait_for_timeout(1200)
        await page.screenshot(path=f"{OUT}/{TAG}-1-lino.png")
        out["1-lino"] = await metrics("consultSheet")
        out["1-lino"]["first"] = await page.evaluate("document.querySelector('#consultMsgs .bub p').textContent")
        await page.click("#consultX"); await page.wait_for_timeout(1600)

        # 2) 성인·위인
        await page.evaluate("location.hash='amateur'"); await page.wait_for_timeout(1200)
        await page.click('[data-am-tab="great"]'); await page.wait_for_timeout(800)
        await page.click("#greatGridCards [data-great-open]"); await page.wait_for_timeout(900)
        await page.fill("#amChatInput", "요즘 사람들이 왜 한글을 어려워할까요?")
        await page.click("#amChatSend"); await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/{TAG}-2-great.png")
        out["2-great"] = await metrics("amChat")
        await page.click("#amChatClose"); await page.wait_for_timeout(400)

        # 3) 판크 전문가 / 4) 아마추어
        await page.evaluate("location.hash='amPeople'"); await page.wait_for_timeout(1800)
        cards = await page.query_selector_all("#pancResults [data-panc-open]")
        out["pancCards"] = len(cards)
        if len(cards) >= 2:
            await cards[0].click(); await page.wait_for_timeout(900)
            await page.screenshot(path=f"{OUT}/{TAG}-3-panc-pro.png")
            out["3-panc-pro"] = await metrics("amChat")
            await page.click("#amChatClose"); await page.wait_for_timeout(400)
            cards = await page.query_selector_all("#pancResults [data-panc-open]")
            await cards[1].click(); await page.wait_for_timeout(900)
            await page.fill("#amChatInput", "다둥이 아빠는 하루에 몇 시간 잠을 자요?")
            await page.click("#amChatSend"); await page.wait_for_timeout(900)
            await page.screenshot(path=f"{OUT}/{TAG}-4-panc-amateur.png")
            out["4-panc-amateur"] = await metrics("amChat")
            await page.click("#amChatClose"); await page.wait_for_timeout(400)

        # 5~7) 가족: 부모님 / 자식 / 반려동물
        await page.evaluate("location.hash='drawer'"); await page.wait_for_timeout(1200)
        out["authed"] = await page.evaluate("!document.getElementById('shelfBody').hidden")
        await page.screenshot(path=f"{OUT}/{TAG}-0-drawer.png")
        await page.screenshot(path=f"{OUT}/{TAG}-0b-drawer-list.png", full_page=True)
        people = [
            ("5-fam-parent", [("famRelation", "어머니"), ("famName", "어머니"), ("famBirthday", "1944-03-02"), ("famHome", "전북 고창"),
                              ("famCallsMe", "영도야"), ("famTone", "다정하고 느린 말투"), ("famHabits", "밥은 먹었니"),
                              ("famCharacter", "조용하고 넉넉함"), ("famLikes", "텃밭, 된장찌개"), ("famWorries", "아들 건강"),
                              ("famMemory", "새벽에 보리밥 해 주시던 일"), ("famRules", "걱정만 하지 말 것")], "어머니, 요즘 어떻게 지내세요?"),
            ("6-fam-son", [("famRelation", "아들"), ("famName", "아들 준호"), ("famBirthday", "1995-09-12"), ("famHome", "서울"),
                           ("famCallsMe", "아빠"), ("famTone", "밝고 장난기 있는 말투"), ("famHabits", "아빠 뭐 해"),
                           ("famCharacter", "낙천적"), ("famLikes", "축구, 라면"), ("famWorries", "회사 일"),
                           ("famMemory", "새벽 축구"), ("famRules", "훈계하지 말 것")], "아들아, 요즘 어떻게 지내?"),
        ]
        for label, fields, msg in people:
            await page.click("#shelfBody [data-fam-new]"); await page.wait_for_timeout(700)
            for fid, val in fields:
                try: await page.fill("#" + fid, val)
                except Exception: pass
            await page.click("#famSave"); await page.wait_for_timeout(1000)
            await page.fill("#fchatInput", msg)
            await page.click("#fchatSend"); await page.wait_for_timeout(900)
            await page.screenshot(path=f"{OUT}/{TAG}-{label}.png")
            out[label] = await metrics("famChat")
            out[label]["name"] = await page.evaluate("document.getElementById('fchatName').textContent")
            out[label]["sub"] = await page.evaluate("document.getElementById('fchatSub').textContent")
            await page.click("#fchatX"); await page.wait_for_timeout(500)
        # 반려동물
        await page.click("#shelfBody [data-fam-new]"); await page.wait_for_timeout(600)
        await page.click('[data-fam-kind="pet"]'); await page.wait_for_timeout(300)
        for fid, val in [("petName", "보리"), ("petSpecies", "고양이 · 코리안숏헤어"), ("petAge", "2018~2025 · 7년"),
                         ("petSnacks", "츄르"), ("petPlay", "레이저 포인터"), ("petQuirk", "이불 속에 숨기"),
                         ("petSounds", "갸르릉"), ("petCharacter", "도도함"), ("petMemory", "겨울 이불 속"), ("petMessage", "고마웠어")]:
            try: await page.fill("#" + fid, val)
            except Exception: pass
        await page.click("#famSave"); await page.wait_for_timeout(1000)
        await page.fill("#fchatInput", "보리야, 잘 지냈어?")
        await page.click("#fchatSend"); await page.wait_for_timeout(900)
        await page.screenshot(path=f"{OUT}/{TAG}-7-fam-pet.png")
        out["7-fam-pet"] = await metrics("famChat")
        out["7-fam-pet"]["name"] = await page.evaluate("document.getElementById('fchatName').textContent")
        await page.click("#fchatX"); await page.wait_for_timeout(400)

        # 8) 예시(demo)
        await page.evaluate("location.hash='market'"); await page.wait_for_timeout(900)
        await page.click('#mktGrid [data-demo="tax"]'); await page.wait_for_timeout(700)
        await page.screenshot(path=f"{OUT}/{TAG}-8-demo.png")
        out["8-demo"] = await metrics("demoSheet")
        out["8-demo"]["title"] = await page.evaluate("document.getElementById('demoTitle').textContent")
        out["en_t2"] = await page.evaluate("window.AIDODO_SET_LANG('en') || window.AIDODO_T2('메시지를 입력하세요')")
        await page.wait_for_timeout(1200)
        out["en_t2"] = await page.evaluate("window.AIDODO_T2('메시지를 입력하세요')")
        out["en_t2b"] = await page.evaluate("window.AIDODO_T2('성인·위인 · 판크 명함')")
        out["en_t2c"] = await page.evaluate("window.AIDODO_T2('아직 만든 AI 모델이 없습니다.')")
        await page.evaluate("window.AIDODO_SET_LANG('ko')")
        await page.wait_for_timeout(600)
        out["overflow"] = await page.evaluate("({doc:document.documentElement.scrollWidth,win:document.documentElement.clientWidth})")
        out["errs"] = errs[:8]
        await b.close()
    print("RESULT " + json.dumps(out, ensure_ascii=False, indent=1))

asyncio.run(main())
