import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json
ROOT = "/workspace/work/pro-aidodo"
OUT = os.path.join(ROOT, "screenshots")
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = "https://pro.aidodo.kr/?lang=ko"
from playwright.async_api import async_playwright

async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:160]))
        await page.goto(BASE, wait_until="domcontentloaded")
        await page.wait_for_timeout(3500)

        async def metrics(name):
            return await page.evaluate("""(name)=>{
              const s=document.getElementById(name); const box=s.querySelector('.consult-box,.fchat-box,.demo-box');
              const m=s.querySelector('.consult-msgs,.fchat-msgs');
              const h=s.querySelector('.consult-head,.fchat-head'); const f=s.querySelector('.consult-form,.fchat-foot');
              const r=x=>x?Math.round(x.getBoundingClientRect().height):0;
              const vis=e=>{if(!e)return 'none';const c=getComputedStyle(e);const rc=e.getBoundingClientRect();return c.display==='none'?'hidden':Math.round(rc.height);};
              return {box:r(box),head:r(h),msgs:r(m),form:r(f),pct:Math.round(r(m)/r(box)*100),
                tags:vis(s.querySelector('.fchat-tags')), note:vis(s.querySelector('.fchat-note')),
                pancBtn:vis(s.querySelector('#fchatPanc')), meta:vis(s.querySelector('.consult-meta')),
                fee:vis(s.querySelector('.consult-fee')), timer:vis(s.querySelector('#consultTimer')),
                start:vis(s.querySelector('.consult-start')), actions:vis(s.querySelector('.consult-actions')),
                widget:vis(document.querySelector('[data-aidodo-cs]')),
                title:(s.querySelector('.consult-name,.fchat-name')||{}).textContent,
                sub:(s.querySelector('.consult-role,.fchat-sub')||{}).textContent,
                sendW: r(s.querySelector('.fchat-inputrow .btn, .consult-inputrow .btn')),
                inputW: r(s.querySelector('.fchat-inputrow textarea, .consult-inputrow textarea'))};
            }""", name)

        # 로그인 체험
        await page.evaluate("location.hash='drawer'"); await page.wait_for_timeout(1000)
        await page.click("#shelfDemoBtn"); await page.wait_for_timeout(600)
        await page.screenshot(path=f"{OUT}/live-drawer-390.png")
        # 1) 전문가(리노)
        await page.evaluate("location.hash='market'"); await page.wait_for_timeout(2500)
        live = await page.query_selector("#mktGrid .mkt-card.is-live [data-consult]")
        out["liveCard"] = bool(live)
        await live.click(); await page.wait_for_timeout(3000)
        out["1-lino"] = await metrics("consultSheet")
        await page.fill("#consultInput", "견적 작성을 줄이려면 어디서부터 손대야 할까요?")
        await page.click("#consultSend"); await page.wait_for_timeout(6000)
        out["1-reply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#consultMsgs .bub p')).pop().textContent.slice(0,90)")
        await page.screenshot(path=f"{OUT}/live-1-lino-390.png")
        await page.click("#consultX"); await page.wait_for_timeout(2500)
        out["consultClosed"] = await page.evaluate("document.getElementById('consultSheet').hidden")

        # 2) 성인·위인
        await page.evaluate("location.hash='amateur'"); await page.wait_for_timeout(2500)
        await page.click('[data-am-tab="great"]'); await page.wait_for_timeout(1200)
        await page.screenshot(path=f"{OUT}/live-02-great-list-390.png")
        await page.click("#greatGridCards [data-great-open]"); await page.wait_for_timeout(900)
        await page.fill("#amChatInput", "요즘 사람을 어떻게 키워야 할까요?")
        await page.click("#amChatSend"); await page.wait_for_timeout(5000)
        out["2-great"] = await metrics("amChat")
        await page.screenshot(path=f"{OUT}/live-2-great-390.png")
        await page.click("#amChatClose"); await page.wait_for_timeout(500)

        # 3) 판크 전문가 / 4) 아마추어
        await page.click('[data-am-tab="panc"]'); await page.wait_for_timeout(3000)
        await page.screenshot(path=f"{OUT}/live-03-panc-list-390.png")
        names = await page.evaluate("[].map.call(document.querySelectorAll('#pancResults .am-name'),e=>e.textContent)")
        out["pancNames"] = names[:6]
        cards = await page.query_selector_all("#pancResults [data-panc-open]")
        idx_pro = next((i for i,n in enumerate(names) if "케이알시스" in n or "이영도" in n), 0)
        if idx_pro > 0:
            await cards[idx_pro].click(); await page.wait_for_timeout(900)
            out["3-panc-pro"] = await metrics("amChat")
            await page.screenshot(path=f"{OUT}/live-3-panc-pro-390.png")
            await page.click("#amChatClose"); await page.wait_for_timeout(400)
        cards = await page.query_selector_all("#pancResults [data-panc-open]")
        idx_ama = 0 if idx_pro != 0 else 1
        if len(cards) > idx_ama:
            await cards[idx_ama].click(); await page.wait_for_timeout(900)
            out["4-panc-amateur"] = await metrics("amChat")
            await page.screenshot(path=f"{OUT}/live-4-panc-amateur-390.png")
            await page.click("#amChatClose"); await page.wait_for_timeout(400)

        # 5~7) 가족: 부모님 / 자식 / 반려동물
        await page.evaluate("location.hash='drawer'"); await page.wait_for_timeout(1200)
        await page.screenshot(path=f"{OUT}/live-0-drawer-390.png")
        people = [
            ("5-fam-parent", [("famRelation", "어머니"), ("famName", "어머니"), ("famBirthday", "1944-03-02"), ("famHome", "전북 고창"),
                              ("famCallsMe", "영도야"), ("famTone", "다정하고 느린 말투"), ("famHabits", "밥은 먹었니"),
                              ("famCharacter", "조용하고 넉넉함"), ("famLikes", "텃밭, 된장찌개"), ("famWorries", "아들 건강"),
                              ("famMemory", "새벽에 보리밥 해 주시던 일"), ("famRules", "걱정만 하지 말 것")], "어머니, 요즘 어떻게 지내세요?"),
            ("6-fam-son", [("famRelation", "아들"), ("famName", "준호"), ("famBirthday", "1995-09-12"), ("famHome", "서울"),
                           ("famCallsMe", "아빠"), ("famTone", "밝고 장난기 있는 말투"), ("famHabits", "아빠 뭐 해"),
                           ("famCharacter", "낙천적"), ("famLikes", "축구, 라면"), ("famWorries", "회사 일"),
                           ("famMemory", "새벽 축구"), ("famRules", "훈계하지 말 것")], "아들아, 요즘 어떻게 지내?"),
        ]
        for label, fields, msg in people:
            await page.click("#shelfBody [data-fam-new]"); await page.wait_for_timeout(800)
            for fid, val in fields:
                try: await page.fill("#" + fid, val)
                except Exception: pass
            await page.click("#famSave"); await page.wait_for_timeout(1200)
            await page.fill("#fchatInput", msg)
            await page.click("#fchatSend"); await page.wait_for_timeout(6000)
            out[label] = await metrics("famChat")
            await page.screenshot(path=f"{OUT}/live-{label}-390.png")
            await page.click("#fchatX"); await page.wait_for_timeout(500)
        # 반려동물 (탄이)
        await page.click("#shelfBody [data-fam-new]"); await page.wait_for_timeout(700)
        await page.click('[data-fam-kind="pet"]'); await page.wait_for_timeout(400)
        for fid, val in [("petName", "탄이"), ("petSpecies", "강아지 · 말티즈"), ("petAge", "2019~2025 · 6년"),
                         ("petSnacks", "닭가슴살"), ("petPlay", "공 던지기"), ("petQuirk", "발끝만 보면 배를 보인다"),
                         ("petSounds", "낑낑"), ("petCharacter", "겁 많고 다정함"), ("petMemory", "현관에서 기다리던 것"), ("petMessage", "고마웠어")]:
            try: await page.fill("#" + fid, val)
            except Exception: pass
        await page.click("#famSave"); await page.wait_for_timeout(1200)
        await page.fill("#fchatInput", "탄이야, 잘 지냈어?")
        await page.click("#fchatSend"); await page.wait_for_timeout(6000)
        out["7-fam-pet"] = await metrics("famChat")
        await page.screenshot(path=f"{OUT}/live-7-fam-pet-390.png")
        await page.click("#fchatX"); await page.wait_for_timeout(400)

        # 8) 예시
        await page.evaluate("location.hash='market'"); await page.wait_for_timeout(1000)
        await page.click('#mktGrid [data-demo="tax"]'); await page.wait_for_timeout(800)
        out["8-demo"] = await metrics("demoSheet")
        await page.screenshot(path=f"{OUT}/live-8-demo-390.png")
        out["overflow"] = await page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
        out["errs"] = errs[:6]
        await b.close()
    print("RESULT " + json.dumps(out, ensure_ascii=False, indent=1))
asyncio.run(main())
