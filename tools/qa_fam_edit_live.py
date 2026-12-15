"""라이브 검증 — pro.aidodo.kr 가족·반려동물 [수정 · 추가 학습] + 프로필 사진 + 말만 하는 대화.

  python3 tools/qa_fam_edit_live.py

· 로그인 체험(브라우저 저장)으로 실제 라이브 페이지에서 카드 생성 → 사진 → 수정·추가 학습 → 새로고침 유지
· [대화 이어가기]에서 실제 api.aidodo.kr 응답을 받아 '*' 지문이 없고 학습 내용이 반영되는지 확인
· 1440×900 · 390×844
"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

ROOT = "/workspace/work/pro-aidodo"
OUT = os.path.join(ROOT, "screenshots")
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
LIVE = "https://pro.aidodo.kr/?lang=ko"

IMG = "/tmp/fam-photo-live.png"
if not os.path.exists(IMG):
    im = Image.new("RGB", (720, 720), (250, 205, 90))
    d = ImageDraw.Draw(im)
    d.ellipse((130, 90, 360, 320), fill=(60, 45, 35))
    d.ellipse((360, 90, 590, 320), fill=(60, 45, 35))
    d.ellipse((150, 250, 570, 660), fill=(235, 235, 240))
    im.save(IMG)


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for label, w, h in [("390", 390, 844), ("1440", 1440, 900)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR", service_workers="block")
            page = await ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
            page.on("console", lambda m: errs.append("console.error: " + m.text[:160]) if m.type == "error" else None)
            rec = {}
            resp = await page.goto(LIVE, wait_until="domcontentloaded")
            rec["status"] = resp.status if resp else None
            await page.wait_for_timeout(1800)
            await page.evaluate("location.hash='drawer'")
            await page.wait_for_timeout(1500)
            await page.evaluate("document.querySelector('#shelfDemoBtn') && document.querySelector('#shelfDemoBtn').click()")
            await page.wait_for_timeout(600)

            # 1) 반려동물 모델 만들기 (+ 사진)
            await page.click("[data-fam-new]")
            await page.wait_for_timeout(400)
            await page.click('[data-fam-kind="pet"]')
            await page.fill("#petName", "탄이")
            await page.fill("#petSpecies", "고양이 · 코리안숏헤어")
            await page.fill("#petAge", "2019년생 6살")
            await page.fill("#petSnacks", "츄르, 닭가슴살")
            await page.fill("#petQuirk", "현관에서 마중")
            await page.fill("#petMemory", "겨울 창가에서 해바라기를 오래 바라보던 오후")
            await page.set_input_files("#famPhotoInput", IMG)
            await page.wait_for_timeout(1200)
            rec["photo_preview"] = await page.evaluate("!!document.querySelector('#famPhotoPreview img')")
            rec["photo_len"] = await page.evaluate("(()=>{const s=JSON.parse(localStorage.getItem('aidodo.pro.shelf.v1')||'{}'); return null;})()")
            await page.evaluate("const b=document.querySelector('#famSheet .sheet-box'); if(b) b.scrollTop=0;")
            await page.wait_for_timeout(200)
            await page.screenshot(path=f"{OUT}/live-fam-0-form-{label}.png")
            await page.click("#famSave")
            await page.wait_for_timeout(1500)
            rec["chat_open"] = await page.evaluate("!document.getElementById('famChat').hidden")
            rec["greeting"] = await page.evaluate("(document.querySelector('#fchatMsgs .bub p')||{}).textContent")
            rec["chat_head_photo"] = await page.evaluate("!!document.querySelector('#fchatAva img')")
            await page.screenshot(path=f"{OUT}/live-fam-1-chat-first-{label}.png")
            await page.click("#fchatX")
            await page.wait_for_timeout(500)
            rec["card_photo"] = await page.evaluate("!!document.querySelector('#famGrid .fam-ava img')")
            rec["recent_photo"] = await page.evaluate("!!document.querySelector('#recentList .recent-ava img')")
            rec["buttons"] = await page.evaluate("[].map.call(document.querySelectorAll('#famGrid .fam-acts .btn'), b=>b.textContent.trim())")
            rec["card_overflow"] = await page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")

            # 2) 수정 · 추가 학습
            await page.click("[data-fam-edit]")
            await page.wait_for_timeout(600)
            rec["prefill"] = await page.evaluate("({name:(document.getElementById('feName')||{}).value, kind:(document.getElementById('feKindText')||{}).value, survey:[].map.call(document.querySelectorAll('#feSurvey [data-fe-key]'),e=>e.getAttribute('data-fe-key'))})")
            rec["edit_photo"] = await page.evaluate("!!document.querySelector('#fePhotoPreview img')")
            await page.fill("#feTone", "애교 많고 다정한 말투")
            for typ, txt in [
                ("memory", "2019년 겨울, 처음 집에 온 날 현관에서 한참 떨던 일"),
                ("like", "거실 창가 햇볕에서 낮잠 자기"),
                ("caution", "창문을 열어 두면 밖으로 나가려 하니 조심"),
            ]:
                await page.select_option("#feLearnType", typ)
                await page.fill("#feLearnText", txt)
                await page.click("#feLearnAdd")
                await page.wait_for_timeout(200)
            await page.evaluate("const b=document.querySelector('#famEditSheet .sheet-box'); if(b) b.scrollTop=0;")
            await page.wait_for_timeout(200)
            await page.screenshot(path=f"{OUT}/live-fam-2-edit-top-{label}.png")
            await page.evaluate("const s=document.getElementById('feLearnings'); if(s) s.scrollIntoView({block:'center'});")
            await page.wait_for_timeout(200)
            await page.screenshot(path=f"{OUT}/live-fam-3-edit-learnings-{label}.png")
            await page.click("#feSave")
            await page.wait_for_timeout(1000)
            rec["edit_badge"] = await page.evaluate("document.querySelector('[data-fam-edit]').textContent.trim()")

            # 3) 새로고침 후 유지
            await page.reload(wait_until="domcontentloaded")
            await page.wait_for_timeout(1600)
            await page.evaluate("location.hash='drawer'")
            await page.wait_for_timeout(1200)
            rec["after_reload"] = await page.evaluate("(()=>{const c=document.querySelector('#famGrid .fam-card'); if(!c) return null; return {photo:!!c.querySelector('.fam-ava img'), name:c.querySelector('.fam-name').textContent, labels:[].map.call(c.querySelectorAll('.fam-meta'),p=>p.textContent), edits:c.querySelector('[data-fam-edit]').textContent.trim()};})()")
            await page.screenshot(path=f"{OUT}/live-fam-4-reload-{label}.png")

            # 4) 대화 — 실 API 응답, 별표 지문 없어야 한다
            sent = {}
            async def spy(route):
                try: sent.update(json.loads(route.request.post_data or "{}"))
                except Exception: pass
                await route.continue_()
            await page.route("**/v1/pro/amateur/chat", spy)
            await page.click("[data-fam-talk]")
            await page.wait_for_timeout(700)
            await page.fill("#fchatInput", "탄이야, 오늘 뭐 하고 놀았어?")
            await page.click("#fchatSend")
            await page.wait_for_timeout(9000)
            rec["chat_msgs"] = await page.evaluate("[].map.call(document.querySelectorAll('#fchatMsgs .bub p'), p=>p.textContent)")
            rec["learnings_sent"] = [x.get("text") for x in (sent.get("custom", {}).get("learnings") or [])]
            rec["stars_in_chat"] = await page.evaluate("[].some.call(document.querySelectorAll('#fchatMsgs .bub p'), p=>p.textContent.includes('*'))")
            await page.screenshot(path=f"{OUT}/live-fam-5-chat-{label}.png")

            rec["errs"] = [e for e in errs if "favicon" not in e]
            out[label] = rec
            await ctx.close()
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=2))


asyncio.run(main())
