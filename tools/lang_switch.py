import asyncio, threading, http.server, socketserver, functools, json
ROOT = "/workspace/work/pro-aidodo"; PORT = 8207
def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler); httpd.daemon_threads = True; httpd.serve_forever()
threading.Thread(target=serve, daemon=True).start()
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        ctx = await b.new_context(viewport={"width": 390, "height": 844}, locale="ko-KR")
        page = await ctx.new_page()
        errs=[]
        page.on("pageerror", lambda e: errs.append(str(e)[:120]))
        await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang=ko", wait_until="domcontentloaded")
        await page.wait_for_timeout(1800)
        await page.select_option("#langSelect", "en")
        await page.wait_for_timeout(1200)
        out = await page.evaluate("""() => ({
          h1: document.querySelector('#view-market h1').textContent,
          ph: document.getElementById('mktSearch').placeholder,
          chip: document.querySelector('.hm-chips .cat-tab span').textContent,
          rate: document.querySelector('.mc-rate').textContent,
          role: document.querySelector('.mc-role').textContent,
          btn: document.querySelector('#mktGrid .btn').textContent,
          ask: document.querySelector('.mkt-ask-btn').textContent,
          brand: document.querySelector('.brand-sub').textContent
        })""")
        print(json.dumps(out, ensure_ascii=False, indent=1))
        await page.screenshot(path=f"{ROOT}/screenshots/home-390-en.png")
        await page.evaluate("location.hash='guide'"); await page.wait_for_timeout(700)
        g = await page.evaluate("""() => ({h1: document.querySelector('#view-guide h1').textContent,
            secheads: [].slice.call(document.querySelectorAll('.gd-block > h2')).map(function(e){return e.textContent;}),
            ask: document.querySelector('.gd-ask .btn').textContent})""")
        print(json.dumps(g, ensure_ascii=False, indent=1))
        await page.screenshot(path=f"{ROOT}/screenshots/home-guide-390-en.png", full_page=True)
        print("errs", errs)
        await ctx.close(); await b.close()
asyncio.run(main())
