import asyncio, json, sys
from playwright.async_api import async_playwright

BASE = "https://pro.aidodo.kr/?cb=livetest"
HANG = "[\uac00-\ud7a3]"
SCAN = """(sel) => {
  const out = [];
  const root = document.querySelector(sel);
  if (!root) return ['NO ROOT ' + sel];
  const skip = /^(SCRIPT|STYLE|TEXTAREA|CODE|PRE)$/;
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
  let n;
  while (n = w.nextNode()) {
    const p = n.parentNode;
    if (!p || skip.test(p.nodeName)) continue;
    const t = (n.nodeValue || '').trim();
    if (t && /%s/.test(t)) out.push(t.slice(0,100));
  }
  root.querySelectorAll('[placeholder],[aria-label]').forEach(el => {
    ['placeholder','aria-label'].forEach(a => {
      const v = el.getAttribute(a) || '';
      if (v && /%s/.test(v)) out.push(a + ': ' + v.slice(0,100));
    });
  });
  return out;
}""" % (HANG, HANG)

async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--no-sandbox"])
        for w, h in [(1440, 900), (390, 844)]:
            ctx = await b.new_context(viewport={"width": w, "height": h}, locale="ko-KR")
            page = await ctx.new_page()
            errs = []
            page.on("pageerror", lambda e: errs.append("pageerror " + str(e)[:160]))
            page.on("console", lambda m: errs.append("console " + m.text[:160]) if m.type == "error" else None)
            page.on("requestfailed", lambda r: errs.append("reqfail " + r.url[:120]))
            await page.goto(BASE + f"&w={w}", wait_until="domcontentloaded")
            await page.wait_for_timeout(2500)
            d = {}
            d["cards"] = await page.evaluate("document.querySelectorAll('#mktGrid .mkt-card:not([hidden])').length")
            d["lifeCards"] = await page.evaluate("document.querySelectorAll('#mktGrid .mkt-card[data-cat=culture],#mktGrid .mkt-card[data-cat=daily],#mktGrid .mkt-card[data-cat=travel],#mktGrid .mkt-card[data-cat=globalmate],#mktGrid .mkt-card[data-cat=history],#mktGrid .mkt-card[data-cat=global]').length")
            d["trackTabs"] = await page.evaluate("document.querySelectorAll('.track-tab').length")
            d["micro"] = await page.evaluate("document.querySelectorAll('.micro-strip').length")
            d["ov0"] = await page.evaluate("({doc:document.documentElement.scrollWidth,win:document.documentElement.clientWidth})")
            d["menu"] = await page.evaluate("!!document.querySelector('.side-nav a[href=\"#amateur\"]')")
            await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/live-{w}-market.png")
            await page.evaluate("location.hash='amateur'")
            await page.wait_for_timeout(4000)
            d["amCards"] = await page.evaluate("document.querySelectorAll('#amGridCards .am-card').length")
            d["pancCards"] = await page.evaluate("document.querySelectorAll('#pancResults .am-card').length")
            d["pancNote"] = await page.evaluate("document.getElementById('pancIndexNote').textContent.slice(0,80)")
            d["ovAm"] = await page.evaluate("({doc:document.documentElement.scrollWidth,win:document.documentElement.clientWidth})")
            await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/live-{w}-amateur.png")
            # 아마추어 대화
            await page.click("#amGridCards [data-am-open]")
            await page.wait_for_timeout(700)
            d["chatName"] = await page.evaluate("document.getElementById('amChatName').textContent")
            await page.fill("#amChatInput", "안녕! 나트랑에 처음 왔어. 내일 하루 어떻게 보내면 좋을까?")
            await page.click("#amChatSend")
            await page.wait_for_timeout(9000)
            d["reply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#amChatMsgs .bub p')).map(e=>e.textContent).slice(-1)[0].slice(0,140)")
            d["status"] = await page.evaluate("document.getElementById('amChatStatus').textContent")
            await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/live-{w}-amchat.png")
            await page.click("#amChatClose")
            await page.wait_for_timeout(300)
            # 판크 명함 대화
            await page.click("#pancResults .am-card [data-panc-open]")
            await page.wait_for_timeout(700)
            d["pancName"] = await page.evaluate("document.getElementById('amChatName').textContent")
            await page.fill("#amChatInput", "안녕하세요, 어떤 일을 하시는 분인가요?")
            await page.click("#amChatSend")
            await page.wait_for_timeout(18000)
            d["pancReply"] = await page.evaluate("[].slice.call(document.querySelectorAll('#amChatMsgs .bub p')).map(e=>e.textContent).slice(-1)[0].slice(0,140)")
            d["pancStatus"] = await page.evaluate("document.getElementById('amChatStatus').textContent")
            await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/live-{w}-pancchat.png")
            await page.click("#amChatClose")
            d["errs"] = errs[:8]
            res[str(w)] = d
            await ctx.close()
        # 5개국어 한글 잔존
        langres = {}
        for lang in ["en", "ja", "vi", "zh"]:
            ctx = await b.new_context(viewport={"width": 390, "height": 844})
            page = await ctx.new_page()
            await page.goto(f"https://pro.aidodo.kr/?lang={lang}&cb=live{lang}", wait_until="domcontentloaded")
            await page.wait_for_timeout(2500)
            r = {}
            r["market"] = await page.evaluate(SCAN, "#view-market")
            r["drawer"] = await page.evaluate(SCAN, "#view-drawer")
            await page.evaluate("location.hash='amateur'")
            await page.wait_for_timeout(4000)
            r["amateur"] = await page.evaluate(SCAN, "#view-amateur")
            await page.click("#amGridCards [data-am-open]")
            await page.wait_for_timeout(800)
            r["amchat"] = await page.evaluate(SCAN, "#amChat")
            await page.screenshot(path=f"/workspace/work/pro-aidodo/screenshots/live-{lang}-amchat.png")
            langres[lang] = {k: v[:8] for k, v in r.items()}
            await ctx.close()
        await b.close()
    print("RESULT " + json.dumps({"widths": res, "langs": langres}, ensure_ascii=False, indent=1))

asyncio.run(main())
