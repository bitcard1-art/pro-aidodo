import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json, subprocess, time
from playwright.async_api import async_playwright
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
ROOT = "/workspace/work/pro-aidodo"

async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", "8931", "--bind", "127.0.0.1"], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.2)
    out = {}
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, locale="ko-KR")
            page = await ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
            page.on("console", lambda m: errs.append("console." + m.type + ": " + m.text[:160]) if m.type == "error" else None)
            await page.goto("http://127.0.0.1:8931/index.html?lang=ko#drawer", wait_until="domcontentloaded")
            await page.wait_for_timeout(3000)
            out["errs_before"] = [e for e in errs if "favicon" not in e]
            out["hasShelf"] = await page.evaluate("!!window.AIDODO_SHELF")
            out["guestEmpty"] = await page.evaluate("document.getElementById('famEmpty') && !document.getElementById('famEmpty').hidden")
            await page.click("#shelfDemoBtn"); await page.wait_for_timeout(500)
            await page.click("[data-fam-new]"); await page.wait_for_timeout(600)
            await page.click('[data-fam-kind="pet"]'); await page.wait_for_timeout(300)
            await page.fill("#petName", "탄이")
            await page.fill("#petSpecies", "고양이")
            await page.fill("#petCharacter", "애교 많고 반겨주는 말투")
            await page.click("#famSave"); await page.wait_for_timeout(1500)
            out["cardName"] = await page.evaluate("(document.querySelector('.fam-card .fam-name')||{}).textContent || null")
            out["syncedFlag"] = await page.evaluate("JSON.stringify((JSON.parse(localStorage.getItem('aidodo.pro.shelf.v1')||'{}').famSynced)||[])")
            out["famChatOpen"] = await page.evaluate("!document.getElementById('famChat').hidden")
            await page.screenshot(path="/workspace/work/pro-aidodo/screenshots/famsync-local-390.png")
            out["errs_after"] = [e for e in errs if "favicon" not in e and "Failed to load resource" not in e]
            await b.close()
    finally:
        srv.terminate()
    print(json.dumps(out, ensure_ascii=False, indent=2))

asyncio.run(main())
