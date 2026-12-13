import asyncio,json
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        for w,h,tag in [(1440,900,"d"),(390,844,"m")]:
            pg=await b.new_page(viewport={"width":w,"height":h})
            errs=[]
            pg.on("console", lambda m: errs.append(m.text) if m.type=="error" else None)
            pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto("https://pro.aidodo.kr/?lang=ko", wait_until="networkidle"); await pg.wait_for_timeout(2200)
            # branch 1 -> market
            await pg.click('.br-card[data-branch="find"]'); await pg.wait_for_timeout(1200)
            a=await pg.evaluate("({hash:location.hash, noticeTop: Math.round(document.getElementById('mktNotice').getBoundingClientRect().top)})")
            # branch 2 -> preview
            await pg.evaluate("window.scrollTo(0,0)"); await pg.wait_for_timeout(400)
            await pg.click('.br-card[data-branch="join"]'); await pg.wait_for_timeout(1400)
            c=await pg.evaluate("({hash:location.hash, previewTop: Math.round(document.getElementById('preview').getBoundingClientRect().top), knowFocused: document.activeElement && document.activeElement.id})")
            # notice foot link
            await pg.goto("https://pro.aidodo.kr/#market", wait_until="domcontentloaded"); await pg.wait_for_timeout(1500)
            await pg.click('.mn-foot a'); await pg.wait_for_timeout(1200)
            d=await pg.evaluate("({hash:location.hash, previewTop: Math.round(document.getElementById('preview').getBoundingClientRect().top)})")
            print(tag, json.dumps({"find":a,"join":c,"mnfoot":d,"errors":errs},ensure_ascii=False))
            await pg.close()
        await b.close()
asyncio.run(main())
