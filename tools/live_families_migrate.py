"""라이브 이관 검증 — 이 브라우저(localStorage)에만 있던 모델이 첫 로그인 때 서버로 올라간다.
   AIDODO_COOKIE=aidodo_sid=… python3 tools/live_families_migrate.py"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json
from playwright.async_api import async_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
COOKIE = os.environ.get("AIDODO_COOKIE", "")
VALUE = COOKIE.split("=", 1)[1] if "=" in COOKIE else ""
LOCAL_ID = "fam-local-migcheck"

SEED = {
    "v": 1, "demo": False, "famSynced": [],
    "families": [{
        "id": LOCAL_ID, "kind": "family", "target": "parent", "name": "이관검증어머니",
        "tone": "다정한 말투", "memory": "장독대", "panc": "", "birthday": "", "home": "", "callsMe": "",
        "survey": {"relation": "어머니", "tone": "다정한 말투", "memories": "장독대"},
        "createdAt": 1765000000000,
    }],
    "chats": {}, "recent": [], "letters": [],
}


async def main():
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
        await ctx.add_cookies([{"name": "aidodo_sid", "value": VALUE, "domain": ".aidodo.kr", "path": "/", "secure": True, "sameSite": "Lax"}])
        await ctx.add_init_script("localStorage.setItem('aidodo.pro.shelf.v1', %s);" % json.dumps(json.dumps(SEED, ensure_ascii=False)))
        page = await ctx.new_page()
        errs = []
        page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:180]))
        page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
        await page.goto("https://pro.aidodo.kr/?lang=ko", wait_until="domcontentloaded")
        await page.wait_for_timeout(1200)
        await page.evaluate("location.hash='drawer'")
        await page.wait_for_timeout(7000)
        out["server"] = await page.evaluate("""async () => {
          const r = await fetch('https://api.aidodo.kr/v1/pro/me/families', { credentials: 'include', cache: 'no-store' });
          const d = await r.json().catch(() => null);
          return { ids: (d && d.families || []).map(f => f.id), count: d && d.count };
        }""")
        out["local"] = await page.evaluate("""() => { const s = JSON.parse(localStorage.getItem('aidodo.pro.shelf.v1')||'{}');
          return { ids: (s.families||[]).map(f=>f.id), synced: s.famSynced||[] }; }""")
        out["cards"] = await page.evaluate("document.querySelectorAll('#famGrid .fam-card').length")
        # 정리: 방금 올라간 이관검증 모델을 화면에서 삭제(서버에서도 지워진다)
        if await page.locator(f'#famGrid [data-fam-del="{LOCAL_ID}"]').count():
            await page.locator(f'#famGrid [data-fam-del="{LOCAL_ID}"]').first.click()
            await page.wait_for_timeout(2500)
        out["after_cleanup"] = await page.evaluate("""async () => {
          const r = await fetch('https://api.aidodo.kr/v1/pro/me/families', { credentials: 'include', cache: 'no-store' });
          const d = await r.json().catch(() => null);
          return { ids: (d && d.families || []).map(f => f.id), count: d && d.count };
        }""")
        out["errs"] = [e for e in errs if "favicon" not in e]
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=2))

asyncio.run(main())
