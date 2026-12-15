"""가족·반려동물 [수정 · 추가 학습] + 프로필 사진 + 말만 하는 대화 — 로컬 QA (390·1440, ko/en)

  python3 tools/qa_fam_edit.py

· 로그인 체험(브라우저 저장)으로 카드 만들기 → 사진 선택 → 저장
· [수정 · 추가 학습] → 학습 2건 추가 → 저장 → 새로고침 후 유지
· [대화 이어가기] → 서버 응답(모의)에 별표 지문이 있어도 화면에 '*' 가 없어야 한다
"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, functools, http.server, json, socketserver, threading
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw

ROOT = "/workspace/work/pro-aidodo"
OUT = os.path.join(ROOT, "screenshots")
PORT = 8186
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"

# 프로필 사진 테스트용 이미지 (600x600 → 320px 로 줄어야 한다)
IMG = "/tmp/fam-photo.png"
im = Image.new("RGB", (600, 600), (250, 205, 90))
d = ImageDraw.Draw(im)
d.ellipse((110, 90, 330, 300), fill=(60, 45, 35))
d.ellipse((270, 90, 490, 300), fill=(60, 45, 35))
d.ellipse((130, 230, 470, 540), fill=(235, 235, 240))
im.save(IMG)


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", PORT), h)
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()


GREET = {"ok": True, "reply": "*꼬리를 세차게 흔들며 달려온다* 탄이야! 오늘 어디 갔었어?", "replySource": "gemini"}


async def main():
    serve()
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for label, w, h in [("390", 390, 844), ("1440", 1440, 900)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR", service_workers="block")
            await ctx.route("**/v1/pro/me/families**", lambda r: asyncio.ensure_future(
                r.fulfill(status=401, content_type="application/json", body='{"ok":false,"authenticated":false}')))
            await ctx.route("**/v1/pro/amateur/chat", lambda r: asyncio.ensure_future(
                r.fulfill(status=200, content_type="application/json", body=json.dumps(GREET, ensure_ascii=False))))
            page = await ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
            page.on("console", lambda m: errs.append("console.error: " + m.text[:160]) if m.type == "error" else None)
            rec = {}
            await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang=ko", wait_until="domcontentloaded")
            await page.wait_for_timeout(800)
            await page.evaluate("location.hash='drawer'")
            await page.wait_for_timeout(1500)
            await page.evaluate("document.querySelector('#shelfDemoBtn') && document.querySelector('#shelfDemoBtn').click()")
            await page.wait_for_timeout(500)

            # 1) 반려동물 모델 만들기 (+ 사진)
            await page.click("[data-fam-new]")
            await page.wait_for_timeout(300)
            await page.click('[data-fam-kind="pet"]')
            await page.fill("#petName", "탄이")
            await page.fill("#petSpecies", "고양이 · 코리안숏헤어")
            await page.fill("#petAge", "2019년생 6살")
            await page.fill("#petSnacks", "츄르, 닭가슴살")
            await page.fill("#petQuirk", "현관에서 마중")
            await page.fill("#petMemory", "겨울 창가에서 해바라기를 오래 바라보던 오후")
            await page.set_input_files("#famPhotoInput", IMG)
            await page.wait_for_timeout(900)
            rec["photo_preview"] = await page.evaluate("!!document.querySelector('#famPhotoPreview img')")
            await page.evaluate("const b=document.querySelector('#famSheet .sheet-box'); if(b) b.scrollTop=0;")
            await page.wait_for_timeout(250)
            await page.screenshot(path=f"{OUT}/fam-edit-0-form-{label}.png")
            await page.click("#famSave")
            await page.wait_for_timeout(1200)
            rec["chat_opened"] = await page.evaluate("!document.getElementById('famChat').hidden")
            rec["chat_head_photo"] = await page.evaluate("!!document.querySelector('#fchatAva img')")
            await page.screenshot(path=f"{OUT}/fam-edit-0-create-{label}.png")
            await page.click("#fchatX")
            await page.wait_for_timeout(400)
            rec["card_photo"] = await page.evaluate("!!document.querySelector('#famGrid .fam-ava img')")
            rec["card_buttons"] = await page.evaluate("[].map.call(document.querySelectorAll('#famGrid .fam-acts .btn'), b=>b.textContent.trim())")
            rec["edit_visible_390"] = await page.evaluate("(()=>{const b=document.querySelector('[data-fam-edit]'); if(!b) return null; const r=b.getBoundingClientRect(); return {w:Math.round(r.width),h:Math.round(r.height),right:Math.round(r.right)};})()")

            # 2) 수정 · 추가 학습
            await page.click("[data-fam-edit]")
            await page.wait_for_timeout(500)
            rec["edit_prefill"] = await page.evaluate("({name:(document.getElementById('feName')||{}).value, kind:(document.getElementById('feKindText')||{}).value, tone:(document.getElementById('feTone')||{}).value, survey:[].map.call(document.querySelectorAll('#feSurvey [data-fe-key]'),e=>e.getAttribute('data-fe-key'))})")
            rec["edit_photo_shown"] = await page.evaluate("!!document.querySelector('#fePhotoPreview img')")
            await page.evaluate("const b=document.querySelector('#famEditSheet .sheet-box'); if(b) b.scrollTop=0;")
            await page.wait_for_timeout(200)
            await page.screenshot(path=f"{OUT}/fam-edit-1-top-{label}.png")
            await page.fill("#feTone", "애교 많고 다정한 말투")
            await page.select_option("#feLearnType", "memory")
            await page.fill("#feLearnText", "2019년 겨울, 처음 집에 온 날 현관에서 한참 떨던 일")
            await page.click("#feLearnAdd")
            await page.wait_for_timeout(200)
            await page.select_option("#feLearnType", "caution")
            await page.fill("#feLearnText", "현관문을 열어 두면 밖으로 나가려 하니 조심")
            await page.click("#feLearnAdd")
            await page.wait_for_timeout(200)
            await page.select_option("#feLearnType", "dialog")
            await page.fill("#feLearnText", "아빠: 탄이야 / 탄이: 냐옹, 왔어?")
            await page.click("#feLearnAdd")
            await page.wait_for_timeout(200)
            rec["learn_items"] = await page.evaluate("[].map.call(document.querySelectorAll('#feLearnings .fe-item'), i=>({tag:i.querySelector('.fe-tag').textContent, text:i.querySelector('.fe-text').textContent}))")
            await page.evaluate("const s=document.getElementById('feLearnings'); if(s) s.scrollIntoView({block:'center'});")
            await page.wait_for_timeout(250)
            await page.screenshot(path=f"{OUT}/fam-edit-1-sheet-{label}.png")
            # 학습 수정 → 저장
            await page.click("[data-learn-edit]")
            await page.wait_for_timeout(200)
            await page.fill("#feLearnText", "2019년 겨울, 처음 집에 온 날 현관에서 오래 떨던 일 (수정)")
            await page.click("#feLearnAdd")
            await page.wait_for_timeout(250)
            rec["edited_item"] = await page.evaluate("document.querySelector('#feLearnings .fe-item .fe-text').textContent")
            await page.click("#feSave")
            await page.wait_for_timeout(800)
            rec["card_meta"] = await page.evaluate("[].map.call(document.querySelectorAll('#famGrid .fam-meta'), p=>p.textContent)")
            rec["edit_btn_text"] = await page.evaluate("document.querySelector('[data-fam-edit]').textContent.trim()")

            # 3) 새로고침 후 유지
            await page.reload(wait_until="domcontentloaded")
            await page.wait_for_timeout(900)
            await page.evaluate("location.hash='drawer'")
            await page.wait_for_timeout(500)
            rec["after_reload"] = await page.evaluate("(()=>{const c=document.querySelector('#famGrid .fam-card'); return {photo:!!(c&&c.querySelector('.fam-ava img')), metas:c?[].map.call(c.querySelectorAll('.fam-meta'),p=>p.textContent):[], name:c&&c.querySelector('.fam-name').textContent};})()")
            await page.screenshot(path=f"{OUT}/fam-edit-2-after-reload-{label}.png")

            # 4) 대화 — 학습 반영 요청 본문 + 별표 제거
            sent = {}
            async def capture(route):
                sent.update(json.loads(route.request.post_data or "{}"))
                await route.fulfill(status=200, content_type="application/json", body=json.dumps(GREET, ensure_ascii=False))
            await page.unroute("**/v1/pro/amateur/chat")
            await page.route("**/v1/pro/amateur/chat", capture)
            await page.click("[data-fam-talk]")
            await page.wait_for_timeout(500)
            rec["chat_first_msg"] = await page.evaluate("document.querySelector('#fchatMsgs .bub p').textContent")
            await page.fill("#fchatInput", "탄이야, 오늘 뭐 했어?")
            await page.click("#fchatSend")
            await page.wait_for_timeout(1200)
            rec["chat_msgs"] = await page.evaluate("[].map.call(document.querySelectorAll('#fchatMsgs .bub p'), p=>p.textContent)")
            rec["sent_custom"] = {k: sent.get("custom", {}).get(k) for k in ("kind", "name", "learnings")}
            await page.screenshot(path=f"{OUT}/fam-edit-3-chat-{label}.png")

            # 5) 5개국어 — 영어 전환 후 수정 시트
            await page.click("#fchatX")
            await page.wait_for_timeout(300)
            await page.select_option("#langSelect", "en")
            await page.wait_for_timeout(900)
            await page.click("[data-fam-edit]")
            await page.wait_for_timeout(600)
            rec["en"] = await page.evaluate("(()=>{const t=document.getElementById('famEditSheet').innerText; return {hasEdit: t.includes('Edit · teach more'), hasNotes: t.includes('Added notes'), hasPhoto: t.includes('Profile photo'), hangul:(t.match(/[가-힣]{2,}/g)||[]).slice(0,8)};})()")
            await page.screenshot(path=f"{OUT}/fam-edit-4-en-{label}.png")
            rec["errs"] = [e for e in errs if "favicon" not in e and "401" not in e]
            out[label] = rec
            await ctx.close()
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=2))


asyncio.run(main())
