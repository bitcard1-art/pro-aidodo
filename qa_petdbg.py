import asyncio, threading, http.server, socketserver, functools, json
ROOT = "/workspace/work/pro-aidodo"; PORT = 8138
def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    s = socketserver.TCPServer(("127.0.0.1", PORT), h); s.daemon_threads=True; s.serve_forever()
threading.Thread(target=serve, daemon=True).start()
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox","--disable-web-security"])
        for w,h in [(390,844),(1440,900)]:
            page = await b.new_page(viewport={"width":w,"height":h})
            await page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="domcontentloaded")
            await page.wait_for_timeout(1200)
            await page.evaluate("location.hash='drawer'")
            await page.wait_for_timeout(400)
            await page.click("#view-drawer [data-shelf-demo]")
            await page.wait_for_timeout(300)
            await page.click("#shelfBody [data-fam-new]")
            await page.wait_for_timeout(400)
            await page.click('[data-fam-kind="pet"]')
            await page.wait_for_timeout(400)
            info = await page.evaluate("""() => {
              const el = document.getElementById('petName');
              const box = document.querySelector('.fam-box');
              const r = el.getBoundingClientRect();
              const cs = getComputedStyle(el);
              const pr = el.closest('[data-fam-q]');
              return {rect:{x:r.x,y:r.y,w:r.width,h:r.height}, disp:cs.display, vis:cs.visibility, op:cs.opacity,
                      qDisp:getComputedStyle(pr).display, sheetHidden:document.getElementById('famSheet').hidden,
                      boxRect:(b=>b?{y:b.y,h:b.height}:null)(box.getBoundingClientRect()), boxScroll:box.scrollTop, boxSH:box.scrollHeight, boxCH:box.clientHeight};
            }""")
            print(w, json.dumps(info, ensure_ascii=False))
            await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/dbg-{w}-pet.png")
            try:
                await page.fill("#petName","콩이", timeout=4000)
                print(w, "fill ok")
            except Exception as e:
                print(w, "fill fail", str(e)[:200])
            await page.close()
        await b.close()
asyncio.run(main())
