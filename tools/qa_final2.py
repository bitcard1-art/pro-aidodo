import asyncio, threading, http.server, socketserver, functools, sys, json, re

ROOT = "/workspace/work/pro-aidodo"
PORT = 8204

def serve():
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    httpd.daemon_threads = True
    httpd.serve_forever()

threading.Thread(target=serve, daemon=True).start()
from playwright.async_api import async_playwright

VIEWS = ["market", "preview", "who", "guide", "amGreat", "amPeople", "drawer", "money", "packages"]
LANGS = ["ko", "en", "ja", "vi", "zh"]

async def main():
    problems = []
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for w, h in [(390, 844), (1440, 900)]:
            for lang in LANGS:
                ctx = await b.new_context(viewport={"width": w, "height": h}, locale="ko-KR" if lang == "ko" else lang)
                page = await ctx.new_page()
                errs = []
                page.on("console", lambda m: errs.append(m.text[:120]) if m.type == "error" else None)
                page.on("pageerror", lambda e: errs.append("PAGEERROR " + str(e)[:160]))
                await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang={lang}", wait_until="domcontentloaded")
                await page.wait_for_timeout(1800)
                for v in VIEWS:
                    await page.evaluate(f"location.hash='{v}'")
                    await page.wait_for_timeout(1400 if v in ("amGreat", "amPeople") else 450)
                    r = await page.evaluate("""() => {
                      window.scrollTo(400, 0); const x = window.scrollX; window.scrollTo(0, 0);
                      const vis = [].slice.call(document.querySelectorAll('main > section.view')).filter(function(s){return !s.hidden;}).map(function(s){return s.id;});
                      const scope = vis.length === 1 ? document.getElementById(vis[0]) : null;
                      let hangul = [];
                      if (scope) {
                        hangul = [].slice.call(scope.querySelectorAll('h1,h2,h3,p,button,a.btn,.cat-tab,.sl-t,li,th,td'))
                          .map(function(e){return (e.childElementCount===0 ? e.textContent : '').trim();})
                          .filter(function(t){return t && /[\\uAC00-\\uD7A3]/.test(t);}).slice(0,3);
                      }
                      return {scrollX: x, views: vis, hangul: hangul};
                    }""")
                    tag = f"{w}-{lang}-{v}"
                    if r["scrollX"] > 0:
                        problems.append(("overflow", tag, r["scrollX"]))
                    if len(r["views"]) != 1:
                        problems.append(("views", tag, r["views"]))
                    if lang != "ko" and r["hangul"] and v in ("market", "guide", "preview", "who"):
                        problems.append(("hangul", tag, r["hangul"]))
                bad = [e for e in errs if "CORS" not in e and "ERR_FAILED" not in e and "api.aidodo.kr" not in e and "cs.aidodo.kr" not in e]
                if bad:
                    problems.append(("err", f"{w}-{lang}", bad[:3]))
                await ctx.close()
        await b.close()
    print(json.dumps(problems, ensure_ascii=False, indent=1) if problems else "ALL CLEAN")

asyncio.run(main())
