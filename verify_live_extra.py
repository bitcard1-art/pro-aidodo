import asyncio, json, sys, os
from playwright.async_api import async_playwright
BASE="https://pro.aidodo.kr"
OUT="screenshots/qa-live-ko"
os.makedirs(OUT, exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        # 404 on a missing path
        pg=await b.new_page(viewport={"width":1440,"height":900})
        r=await pg.goto(BASE+"/this-page-does-not-exist-9137", wait_until="networkidle")
        info=await pg.evaluate("()=>({h1:(document.querySelector('h1')||{}).textContent, links:[...document.querySelectorAll('.nf-actions a')].map(a=>a.getAttribute('href'))})")
        print("MISSING:", r.status if r else None, json.dumps(info,ensure_ascii=False), pg.url)
        await pg.screenshot(path=f"{OUT}/desktop-404.png")
        await pg.close()

        # demo -> real consult on live
        pg=await b.new_page(viewport={"width":1440,"height":900})
        errs=[]
        pg.on("console", lambda m: errs.append(m.type+": "+m.text) if m.type=="error" else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        await pg.goto(BASE+"/?lang=ko", wait_until="networkidle"); await pg.wait_for_timeout(2500)
        btn=pg.locator('#mktGrid .mkt-card:not(.is-live) [data-demo]').first
        await btn.scroll_into_view_if_needed(); await btn.click(); await pg.wait_for_timeout(600)
        await pg.click('#demoCta'); await pg.wait_for_timeout(2500)
        got=await pg.evaluate("({consult:!document.getElementById('consultSheet').hidden, demo:document.getElementById('demoSheet').hidden, name:document.getElementById('consultName').textContent, ph:document.getElementById('consultInput').placeholder})")
        print("DEMO->CONSULT:", json.dumps(got,ensure_ascii=False), "errs", errs)
        await pg.screenshot(path=f"{OUT}/desktop-consult-from-demo.png")
        await pg.close()

        # EN mode check of new areas
        pg=await b.new_page(viewport={"width":1440,"height":900})
        await pg.goto(BASE+"/?lang=en", wait_until="networkidle"); await pg.wait_for_timeout(2500)
        en=await pg.evaluate("""()=>({badge:document.getElementById('mktNoticeBadge').textContent.trim(),
            notice:document.getElementById('mktNoticeText').textContent.trim(),
            branch:[...document.querySelectorAll('.br-t')].map(e=>e.textContent.trim()),
            tags:[...document.querySelectorAll('#mktGrid .mc-tag')].slice(0,3).map(e=>e.textContent.trim()),
            foot:[...document.querySelectorAll('.foot-col b')].map(e=>e.textContent.trim())})""")
        print("EN:", json.dumps(en,ensure_ascii=False))
        await pg.screenshot(path=f"{OUT}/desktop-en.png")
        await pg.close()
        # JA quick
        pg=await b.new_page(viewport={"width":390,"height":844})
        await pg.goto(BASE+"/?lang=ja", wait_until="networkidle"); await pg.wait_for_timeout(2000)
        ja=await pg.evaluate("()=>({badge:document.getElementById('mktNoticeBadge').textContent.trim(), branch:[...document.querySelectorAll('.br-t')].map(e=>e.textContent.trim())})")
        print("JA:", json.dumps(ja,ensure_ascii=False))
        await pg.screenshot(path=f"{OUT}/mobile-ja.png")
        await pg.close()
        await b.close()
asyncio.run(main())
