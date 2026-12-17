import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8899"
OUT = "/workspace/downloads"
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        report = {"console": [], "errors": [], "requests": [], "widths": {}}
        for w, h, name in [(1440, 900, "1440"), (390, 844, "390")]:
            pg = await b.new_page(viewport={"width": w, "height": h})
            pg.on("console", lambda m: report["console"].append([m.type, m.text[:200]]) if m.type in ("error",) else None)
            pg.on("pageerror", lambda e: report["errors"].append(str(e)[:300]))
            pg.on("response", lambda r: report["requests"].append([r.status, r.url]) if "/v1/pro/" in r.url else None)
            await pg.goto(BASE + "/index.html?lang=ko", wait_until="load")
            await pg.wait_for_timeout(1500)
            # 가로 넘침
            sw = await pg.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
            report["widths"][name] = {"scrollWidth": sw[0], "innerWidth": sw[1], "overflow": sw[0] - sw[1]}
            # 검색어 입력 → 서버 추천 요청이 나가는지
            await pg.evaluate("() => { const el = document.getElementById('mktSearch'); el.scrollIntoView(); el.value='세무 신고'; el.dispatchEvent(new Event('input', {bubbles:true})); }")
            await pg.wait_for_timeout(6000)
            q = await pg.evaluate("() => { const el=document.getElementById('mktSearch'); return el ? el.value : null }")
            report.setdefault("searches", []).append({"viewport": name, "value": q})
            await pg.screenshot(path=f"{OUT}/pro-match-{name}.png", full_page=False)
            await pg.close()
        await b.close()
        print(json.dumps(report, ensure_ascii=False, indent=2))
asyncio.run(main())
