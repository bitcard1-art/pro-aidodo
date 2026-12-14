import asyncio, json, sys, os
from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8126").rstrip("/")
OUT = sys.argv[2] if len(sys.argv) > 2 else "screenshots/qa-mock"

EXPERT = {"id":"e1","slug":"lino","displayName":"작가 리노(Lino) · 이영도","roleTitle":"AX 경영진단 · 케이알시스 창업자·의장",
 "category":"ax","categoryLabel":"AX · 경영진단","bio":"업무 하나를 네 쪽 진단서로 쪼개는 AI 분신입니다.",
 "summary":"4쪽 AX 경영진단 리포트 · 24시간 이내 이메일 납품 · $149 (1차 소견 무료)",
 "verifyType":"business","verifyLabel":"사업자 인증","rateMode":"time","rateModeLabel":"시간 단위(10분)",
 "rateUnitLabel":"10분","rateAmount":0,"rateText":"상담 무료","currency":"KRW","live":True}

async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w,h,tag in [(1440,900,"desktop"),(390,844,"mobile")]:
            pg = await b.new_page(viewport={"width":w,"height":h})
            errs=[]
            pg.on("console", lambda m: errs.append(m.type+": "+m.text) if m.type=="error" else None)
            pg.on("pageerror", lambda e: errs.append("pageerror: "+str(e)))
            async def route(route, request):
                u = request.url
                if "/v1/pro/experts" in u and request.method == "GET":
                    await route.fulfill(status=200, content_type="application/json", body=json.dumps({"ok":True,"count":1,"experts":[EXPERT]}))
                elif "/v1/pro/consultations" in u and request.method == "POST" and u.rstrip("/").endswith("consultations"):
                    await route.fulfill(status=201, content_type="application/json", body=json.dumps({"ok":True,"token":"t1",
                        "consultation":{"id":"c1","startedAt":"2026-12-13T00:00:00.000Z","rateMode":"time","rateAmount":0,"currency":"KRW","mode":"demo"},
                        "expert":EXPERT,"messages":[{"role":"expert","content":"안녕하세요. 리노의 AI 분신입니다. 무엇을 도와드릴까요?"}],"notice":""}))
                else:
                    await route.continue_()
            await pg.route("**/v1/pro/**", route)
            await pg.add_init_script("try{localStorage.setItem('aidodo.pro.shelf.v1', JSON.stringify({demo:true, families:[], chats:{}, recent:[]}));}catch(e){}")
            await pg.goto(BASE + "/?lang=ko", wait_until="networkidle")
            await pg.wait_for_timeout(2000)
            info = {"cards": await pg.evaluate("document.querySelectorAll('#mktGrid .mkt-card').length"),
                    "live": await pg.evaluate("document.querySelectorAll('#mktGrid .mkt-card.is-live').length"),
                    "badge": await pg.evaluate("(document.getElementById('mktNoticeBadge')||{}).textContent || ''"),
                    "liveTag": await pg.evaluate("(document.querySelector('#mktGrid .mkt-card.is-live .mc-tag')||{}).textContent || ''"),
                    "liveBill": await pg.evaluate("(document.querySelector('#mktGrid .mkt-card.is-live .mc-bill span:last-child')||{}).textContent || ''")}
            # open consult on live card
            btn = pg.locator('#mktGrid .mkt-card.is-live [data-consult]').first
            await btn.scroll_into_view_if_needed(); await btn.click()
            await pg.wait_for_timeout(1600)
            info["consult"] = await pg.evaluate("""() => ({open: !document.getElementById('consultSheet').hidden,
                name: document.getElementById('consultName').textContent.trim(),
                hint: document.getElementById('consultHint').textContent.trim(),
                hintShown: getComputedStyle(document.getElementById('consultHint')).display !== 'none',
                ph: document.getElementById('consultInput').placeholder,
                meta: document.getElementById('consultMeta').textContent.trim(),
                msgs: document.querySelectorAll('#consultMsgs .consult-msg').length})""")
            await pg.screenshot(path=f"{OUT}/{tag}-consult.png")
            # demo CTA should open the real consult
            await pg.evaluate("document.getElementById('consultSheet').hidden=true; document.body.style.overflow='';")
            dbtn = pg.locator('#mktGrid .mkt-card:not(.is-live) [data-demo]').first
            await dbtn.scroll_into_view_if_needed(); await dbtn.click(); await pg.wait_for_timeout(500)
            await pg.click('#demoCta'); await pg.wait_for_timeout(1800)
            info["demoCtaOpens"] = await pg.evaluate("({demoClosed: document.getElementById('demoSheet').hidden, consultOpen: !document.getElementById('consultSheet').hidden, name: document.getElementById('consultName').textContent.trim()})")
            info["errors"] = errs
            print(json.dumps({"vp":tag, **info}, ensure_ascii=False))
            await pg.close()
        await b.close()

asyncio.run(main())
