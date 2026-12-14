"""라이브 쓰기 검증 — 로그인 상태에서 모델을 만들면 서버에 저장되고, 지우면 서버에서도 사라진다.
   AIDODO_COOKIE=aidodo_sid=… python3 tools/live_families_write.py"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json
from playwright.async_api import async_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
COOKIE = os.environ.get("AIDODO_COOKIE", "")
VALUE = COOKIE.split("=", 1)[1] if "=" in COOKIE else ""


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        await ctx.add_cookies([{"name": "aidodo_sid", "value": VALUE, "domain": ".aidodo.kr", "path": "/", "secure": True, "sameSite": "Lax"}])
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:180]))
        page.on("console", lambda m: errs.append("console.error: " + m.text[:160]) if m.type == "error" else None)
        page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await page.goto("https://pro.aidodo.kr/?lang=ko", wait_until="domcontentloaded")
        await page.wait_for_timeout(1200)
        await page.evaluate("location.hash='drawer'")
        await page.wait_for_timeout(5000)

        async def server_list():
            return await page.evaluate("""async () => {
              const r = await fetch('https://api.aidodo.kr/v1/pro/me/families', { credentials: 'include', cache: 'no-store' });
              const d = await r.json().catch(() => null);
              return { status: r.status, ids: (d && d.families || []).map(f => f.id), count: d && d.count };
            }""")

        out["before"] = await server_list()
        await page.click("[data-fam-new]")
        await page.wait_for_timeout(600)
        await page.fill("#famRelation", "부모님")
        await page.fill("#famName", "검증용어머니")
        await page.fill("#famTone", "다정하고 짧은 말투")
        await page.fill("#famMemory", "부엌에서 불고기 볶던 냄새")
        await page.click("#famSave")
        await page.wait_for_timeout(3500)
        new_id = await page.evaluate("""() => {
            const s = JSON.parse(localStorage.getItem('aidodo.pro.shelf.v1')||'{}');
            const f = (s.families||[]).filter(x => x.name === '검증용어머니')[0];
            return f ? f.id : null;
        }""")
        out["created_id"] = new_id
        out["after_create"] = await server_list()
        out["cardCount"] = await page.evaluate("document.querySelectorAll('#famGrid .fam-card').length")
        # 대화 시트가 열렸으면 닫고 목록으로
        if await page.evaluate("!document.getElementById('famChat').hidden"):
            await page.click("#fchatX")
            await page.wait_for_timeout(500)
        await page.evaluate("location.hash='drawer'")
        await page.wait_for_timeout(800)
        sel = f'#famGrid [data-fam-del="{new_id}"]'
        if new_id and await page.locator(sel).count():
            await page.locator(sel).first.click()
            await page.wait_for_timeout(2500)
        out["after_delete"] = await server_list()
        out["cardCountAfter"] = await page.evaluate("document.querySelectorAll('#famGrid .fam-card').length")
        out["errs"] = [e for e in errs if "favicon" not in e]
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=2))

asyncio.run(main())
