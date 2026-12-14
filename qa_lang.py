import asyncio, threading, http.server, socketserver, functools, json, re
ROOT = "/workspace/work/pro-aidodo"; PORT = 8151
def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=ROOT)
    socketserver.TCPServer.allow_reuse_address = True
    s = socketserver.TCPServer(("127.0.0.1", PORT), h); s.daemon_threads=True; s.serve_forever()
threading.Thread(target=serve, daemon=True).start()
from playwright.async_api import async_playwright

HANG = "[\uac00-\ud7a3]"
SCAN = """(sel) => {
  const out = [];
  const root = document.querySelector(sel);
  if (!root) return ['NO ROOT ' + sel];
  const skip = /^(SCRIPT|STYLE|TEXTAREA|CODE|PRE)$/;
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let n;
  while (n = walker.nextNode()) {
    const p = n.parentNode;
    if (!p || skip.test(p.nodeName)) continue;
    const t = (n.nodeValue || '').trim();
    if (t && /%s/.test(t)) out.push('TEXT: ' + t.slice(0,120));
  }
  root.querySelectorAll('[placeholder],[aria-label],[title]').forEach(el => {
    ['placeholder','aria-label','title'].forEach(a => {
      const v = el.getAttribute(a) || '';
      if (v && /%s/.test(v)) out.push(a.toUpperCase() + ': ' + v.slice(0,120));
    });
  });
  return out;
}""" % (HANG, HANG)

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox","--disable-web-security"])
        for lang in ["en","ja","vi","zh"]:
            ctx = await b.new_context(viewport={"width":390,"height":844}, locale="ko-KR")
            page = await ctx.new_page()
            errs=[]
            page.on("pageerror", lambda e: errs.append(str(e)[:200]))
            await page.goto(f"http://127.0.0.1:{PORT}/index.html?lang={lang}", wait_until="domcontentloaded")
            await page.wait_for_timeout(2500)
            d = {}
            d["market"] = await page.evaluate(SCAN, "#view-market")
            d["drawer"] = await page.evaluate(SCAN, "#view-drawer")
            await page.evaluate("location.hash='amateur'")
            await page.wait_for_timeout(3500)
            d["amateur"] = await page.evaluate(SCAN, "#view-amateur")
            # 시트: 아마추어 대화
            if await page.evaluate("!!document.querySelector('#amGridCards [data-am-open]')"):
                await page.click("#amGridCards [data-am-open]")
                await page.wait_for_timeout(800)
                d["amchat"] = await page.evaluate(SCAN, "#amChat")
                await page.click("#amChatClose")
            # 가족 설문 + 가족 대화 시트
            await page.evaluate("location.hash='drawer'")
            await page.wait_for_timeout(600)
            await page.click("#view-drawer [data-shelf-demo]")
            await page.wait_for_timeout(400)
            await page.click("#shelfBody [data-fam-new]")
            await page.wait_for_timeout(600)
            d["famSheet"] = await page.evaluate(SCAN, "#famSheet")
            await page.click('[data-fam-kind="pet"]')
            await page.wait_for_timeout(400)
            d["petSheet"] = await page.evaluate(SCAN, "#famSheet")
            await page.click("#famCancel")
            await page.wait_for_timeout(300)
            d["famChat"] = await page.evaluate(SCAN, "#famChat")
            await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/lang-{lang}-amateur.png", full_page=False)
            d["errors"] = errs
            res[lang] = d
            await ctx.close()
        await b.close()
    for lang, d in res.items():
        print("=====", lang)
        for k, v in d.items():
            if k == "errors":
                if v: print("  ERR", v)
                continue
            if v: print(" ", k, len(v), v[:30])
asyncio.run(main())
