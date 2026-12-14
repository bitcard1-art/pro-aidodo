import asyncio, threading, http.server, socketserver, functools, sys, json

ROOT = "/workspace/work/pro-aidodo"
PORT = 8206
LANG = sys.argv[1] if len(sys.argv) > 1 else "ko"
PREFIX = sys.argv[2] if len(sys.argv) > 2 else "home"

def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    httpd.daemon_threads = True
    httpd.serve_forever()

threading.Thread(target=serve, daemon=True).start()
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h in [(390, 844), (1440, 900)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, locale="ko-KR" if LANG == "ko" else LANG)
            page = await ctx.new_page()
            await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang={LANG}", wait_until="domcontentloaded")
            await page.wait_for_timeout(2200)
            await page.screenshot(path=f"{ROOT}/screenshots/{PREFIX}-{w}.png")
            await page.screenshot(path=f"{ROOT}/screenshots/{PREFIX}-{w}-full.png", full_page=True)
            await page.click("#sideToggle")
            await page.wait_for_timeout(420)
            await page.screenshot(path=f"{ROOT}/screenshots/{PREFIX}-menu-{w}.png")
            await page.click("#sideClose")
            for v in ["guide", "preview", "who"]:
                await page.evaluate(f"location.hash='{v}'")
                await page.wait_for_timeout(600)
                await page.screenshot(path=f"{ROOT}/screenshots/{PREFIX}-{v}-{w}.png", full_page=(w == 390))
            await ctx.close()
        await b.close()
asyncio.run(main())
