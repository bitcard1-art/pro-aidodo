"""라이브 검증 — 대표님 계정으로 pro.aidodo.kr 내 서랍에 '탄이'가 서버에서 내려와 보이는지.
   AIDODO_COOKIE=aidodo_sid=… python3 tools/live_families_verify.py
   (세션 쿠키는 스크립트가 만들지 않는다 — 검증용으로 임시 발급한 값을 환경변수로 받는다)"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json
from playwright.async_api import async_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
OUT = "/workspace/work/pro-aidodo/screenshots"
COOKIE = os.environ.get("AIDODO_COOKIE", "")
VALUE = COOKIE.split("=", 1)[1] if "=" in COOKIE else ""


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for label, w, h in [("390", 390, 844), ("1440", 1440, 900)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, locale="ko-KR")
            if VALUE:
                await ctx.add_cookies([{"name": "aidodo_sid", "value": VALUE, "domain": ".aidodo.kr", "path": "/", "secure": True, "sameSite": "Lax"}])
            page = await ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:180]))
            page.on("console", lambda m: errs.append("console.error: " + m.text[:160]) if m.type == "error" else None)
            await page.goto("https://pro.aidodo.kr/?lang=ko", wait_until="domcontentloaded")
            await page.wait_for_timeout(1200)
            await page.evaluate("location.hash='drawer'")
            await page.wait_for_timeout(5500)
            who = await page.evaluate("(window.aidodoAccount && window.aidodoAccount.getSession() || {}).user || null")
            cards = await page.evaluate("[].map.call(document.querySelectorAll('#famGrid .fam-card'), c => ({name:(c.querySelector('.fam-name')||{}).textContent, rel:(c.querySelector('.fam-rel')||{}).textContent, meta:(c.querySelector('.fam-meta')||{}).textContent, talk:(c.querySelector('[data-fam-talk]')||{}).getAttribute && c.querySelector('[data-fam-talk]').getAttribute('data-fam-talk')}))")
            out[label] = {"user": (who or {}).get("email") if who else None, "cards": cards, "errs": [e for e in errs if "favicon" not in e]}
            await page.screenshot(path=f"{OUT}/live-fam-drawer-{label}.png", full_page=False)
            tani = page.locator('#famGrid [data-fam-talk="fam-pet-tani"]')
            if await tani.count():
                await tani.first.click()
                await page.wait_for_timeout(2500)
                out[label]["chat"] = await page.evaluate("""() => {
                    const s = document.getElementById('famChat');
                    const msgs = [].map.call(document.querySelectorAll('#fchatMsgs .bub p'), p => p.textContent);
                    return { open: !s.hidden, name: (document.getElementById('fchatName')||{}).textContent,
                             sub: (document.getElementById('fchatSub')||{}).textContent, msgs: msgs.slice(0, 2) };
                }""")
                await page.screenshot(path=f"{OUT}/live-fam-chat-{label}.png")
                await page.click("#fchatX")
                await page.wait_for_timeout(600)
            out[label]["stored"] = await page.evaluate("""() => {
                try { const s = JSON.parse(localStorage.getItem('aidodo.pro.shelf.v1')||'{}');
                  return { families: (s.families||[]).map(f=>f.id), synced: s.famSynced||[] }; } catch(e){ return 'parse_error'; }
            }""")
            await ctx.close()
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=2))

asyncio.run(main())
