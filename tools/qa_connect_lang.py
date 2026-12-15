"""로컬 검증 — 연결 시트의 5개국어 문구(한글 잔존 0, 안내문 제외) + 로그인 체험 상태.

  python3 tools/qa_connect_lang.py
"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json, sys, subprocess, time, socket
from playwright.async_api import async_playwright

ROOT = "/workspace/work/pro-aidodo"
OUT = os.path.join(ROOT, "screenshots")
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = "http://127.0.0.1:8137"
HANGUL = "\uac00\ud7a3"


def serve():
    p = subprocess.Popen([sys.executable, "-m", "http.server", "8137", "--bind", "127.0.0.1"],
                         cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        time.sleep(0.1)
        s = socket.socket(); s.settimeout(0.4)
        try:
            s.connect(("127.0.0.1", 8137)); s.close(); return p
        except Exception:
            s.close()
    return p


async def main():
    srv = serve()
    res = {}
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for lang in ("ko", "en", "ja", "vi", "zh"):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                                      locale="ko-KR", service_workers="block")
            page = await ctx.new_page()
            await page.goto(f"{BASE}/?lang={lang}", wait_until="domcontentloaded")
            await page.wait_for_timeout(1600)
            await page.click("#connectOpen")
            await page.wait_for_timeout(400)
            info = await page.evaluate("""(() => {
              const box = document.querySelector('#connectSheet .sheet-box');
              const clone = box.cloneNode(true);
              clone.querySelectorAll('textarea, .cc-text').forEach(n => n.remove());
              const txt = clone.innerText.replace(/\\s+/g, ' ').trim();
              return {
                title: document.getElementById('connectTitle').textContent.trim(),
                lead: document.querySelector('.cc-lead').textContent.trim().slice(0, 60),
                state: document.getElementById('ccStateK').textContent.trim(),
                copy: document.getElementById('ccCopy').textContent.trim(),
                close: document.getElementById('ccClose').textContent.trim(),
                note: document.getElementById('ccNote').textContent.trim().slice(0, 40),
                hangul: /[\\uAC00-\\uD7A3]/.test(txt.replace(/https?:\\/\\/\\S+/g, '')),
                over: document.documentElement.scrollWidth - window.innerWidth,
                sheetOver: box.scrollWidth - box.clientWidth,
              };
            })()""")
            res[lang] = info
            if lang == "ja":
                await page.screenshot(path=f"{OUT}/conn-local-390-ja.png")
            # 로그인 체험 상태 표시
            if lang == "ko":
                await page.click("#connectClose")
                await page.evaluate("location.hash='drawer'")
                await page.wait_for_timeout(900)
                await page.click("#shelfDemoBtn")
                await page.wait_for_timeout(700)
                await page.evaluate("location.hash='market'")
                await page.wait_for_timeout(900)
                await page.click("#connectOpen")
                await page.wait_for_timeout(500)
                res["ko-demo"] = await page.evaluate(
                    "({state: document.getElementById('ccStateK').textContent.trim(),"
                    " body: document.getElementById('ccStateP').textContent.trim(),"
                    " dataState: document.getElementById('ccState').getAttribute('data-state')})")
                await page.screenshot(path=f"{OUT}/conn-local-390-demo.png")
            await ctx.close()
        await b.close()
    srv.terminate()
    print(json.dumps(res, ensure_ascii=False, indent=2))


asyncio.run(main())
