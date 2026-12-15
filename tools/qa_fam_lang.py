"""5개국어 감사 — 가족 카드·수정 시트·만들기 시트에 한글 UI가 남아 있지 않은지.

  python3 tools/qa_fam_lang.py

사용자 입력은 ASCII(Tani / Cat / Winter window)로만 채워, 남는 한글은 번역 누락으로 본다.
"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, functools, http.server, json, re, socketserver, threading
from playwright.async_api import async_playwright

ROOT = "/workspace/work/pro-aidodo"
PORT = 8188
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", PORT), h)
    s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start()


async def main():
    serve()
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for lang in ("en", "ja", "vi", "zh"):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, locale="en-US", service_workers="block")
            await ctx.route("**/v1/pro/me/families**", lambda r: asyncio.ensure_future(
                r.fulfill(status=401, content_type="application/json", body='{"ok":false,"authenticated":false}')))
            page = await ctx.new_page()
            await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang={lang}", wait_until="domcontentloaded")
            await page.wait_for_timeout(1200)
            await page.evaluate("location.hash='drawer'")
            await page.wait_for_timeout(1200)
            await page.evaluate("document.querySelector('#shelfDemoBtn').click()")
            await page.wait_for_timeout(500)
            await page.click("[data-fam-new]")
            await page.wait_for_timeout(400)
            await page.click('[data-fam-kind="pet"]')
            await page.fill("#petName", "Tani")
            await page.fill("#petSpecies", "Cat")
            await page.fill("#petMemory", "Winter window afternoon")
            texts = {}
            texts["create"] = await page.locator("#famSheet").inner_text()
            await page.evaluate("document.querySelector('#famCancel').click()")
            await page.wait_for_timeout(300)
            # 카드 만들기(사진 없이) → 수정 시트
            await page.click("[data-fam-new]")
            await page.wait_for_timeout(300)
            await page.click('[data-fam-kind="pet"]')
            await page.fill("#petName", "Tani")
            await page.fill("#petSpecies", "Cat")
            await page.fill("#petMemory", "Winter window afternoon")
            await page.click("#famSave")
            await page.wait_for_timeout(1200)
            await page.evaluate("document.querySelector('#fchatX').click()")
            await page.wait_for_timeout(400)
            texts["card"] = await page.locator("#famGrid").inner_text()
            await page.click("[data-fam-edit]")
            await page.wait_for_timeout(500)
            texts["edit"] = await page.locator("#famEditSheet").inner_text()
            hangul = {}
            for where, t in texts.items():
                runs = sorted(set(re.findall(r"[가-힣][가-힣\s·]{1,}", t)))
                hangul[where] = runs
            out[lang] = hangul
            await page.screenshot(path=f"{ROOT}/screenshots/fam-lang-{lang}.png")
            await ctx.close()
        await b.close()
    print(json.dumps(out, ensure_ascii=False, indent=2))


asyncio.run(main())
