import asyncio, json, sys, os
from playwright.async_api import async_playwright

BASE = (sys.argv[1] if len(sys.argv) > 1 else "https://pro.aidodo.kr").rstrip("/")
LANG = sys.argv[3] if len(sys.argv) > 3 else ""
OUT = sys.argv[2] if len(sys.argv) > 2 else "screenshots/qa-20261213"
os.makedirs(OUT, exist_ok=True)

async def page_checks(b, w, h, tag):
    pg = await b.new_page(viewport={"width": w, "height": h}, device_scale_factor=1)
    errs, reqfail = [], []
    pg.on("console", lambda m: errs.append(m.type + ": " + m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
    pg.on("requestfailed", lambda r: reqfail.append(r.url.split("?")[0] + " :: " + str(r.failure)))
    await pg.goto(BASE + "/" + (("?lang=" + LANG) if LANG else ""), wait_until="networkidle")
    await pg.wait_for_timeout(3000)
    res = {}
    res["overflow"] = await pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
    res["overflowers"] = await pg.evaluate("""() => [...document.querySelectorAll('body *')].filter(e => {
        const r = e.getBoundingClientRect();
        return r.width > 0 && r.right > document.documentElement.clientWidth + 1 && getComputedStyle(e).position !== 'fixed';
      }).slice(0,6).map(e => (e.className||e.tagName) + '@' + Math.round(e.getBoundingClientRect().right))""")
    res["branch"] = await pg.evaluate("""() => [...document.querySelectorAll('.mh-branch .br-card')].map(a => ({
        t: a.querySelector('.br-t').textContent.trim(), d: a.querySelector('.br-d').textContent.trim(),
        vis: !!(a.offsetWidth && a.getBoundingClientRect().top < innerHeight)}))""")
    res["notice"] = await pg.evaluate("""() => { const b = document.getElementById('mktNoticeBadge'), t = document.getElementById('mktNoticeText');
        const r = b ? b.getBoundingClientRect() : null;
        return {badge: b && b.textContent.trim(), text: t && t.textContent.trim(),
                inFirstScreenFromMarket: r ? Math.round(r.top) : null}; }""")
    res["cards"] = await pg.evaluate("""() => { const cs=[...document.querySelectorAll('#mktGrid .mkt-card')];
        return {n: cs.length, live: cs.filter(c=>c.classList.contains('is-live')).map(c=>({tag:c.querySelector('.mc-tag').textContent.trim(), bill:c.querySelector('.mc-bill span:last-child') && c.querySelector('.mc-bill span:last-child').textContent.trim()})),
                sample: cs.filter(c=>!c.classList.contains('is-live')).slice(0,3).map(c=>({tag:c.querySelector('.mc-tag').textContent.trim(), bill:c.querySelector('.mc-bill span:last-child') && c.querySelector('.mc-bill span:last-child').textContent.trim()}))}; }""")
    res["login"] = await pg.evaluate("""() => { const a=document.getElementById('aidodoAccount'); if(!a||!a.shadowRoot) return null;
        const btn=a.shadowRoot.querySelector('.aw-btn'), lbl=a.shadowRoot.querySelector('.aw-lbl');
        return {btn: btn && btn.textContent.trim(), label: lbl ? getComputedStyle(lbl).display : null,
                hostW: Math.round(a.getBoundingClientRect().width), right: Math.round(a.getBoundingClientRect().right)}; }""")
    await pg.screenshot(path=f"{OUT}/{tag}-01-market.png")

    # example card → demo sheet
    btn = pg.locator('#mktGrid .mkt-card:not(.is-live) [data-demo]').first
    await btn.scroll_into_view_if_needed()
    await btn.click()
    await pg.wait_for_timeout(700)
    res["demo"] = await pg.evaluate("""() => { const s=document.getElementById('demoSheet');
        return {open: s && !s.hidden, example: document.getElementById('demoExample') && document.getElementById('demoExample').textContent.trim(),
                cta: document.getElementById('demoCta') && document.getElementById('demoCta').textContent.trim(),
                wait: document.getElementById('demoWait') && document.getElementById('demoWait').textContent.trim()}; }""")
    await pg.screenshot(path=f"{OUT}/{tag}-02-demo.png")
    await pg.keyboard.press("Escape")
    await pg.wait_for_timeout(400)

    # real card → consult
    liveBtn = pg.locator('#mktGrid .mkt-card.is-live [data-consult]').first
    if await liveBtn.count():
        await liveBtn.scroll_into_view_if_needed()
        await liveBtn.click()
        await pg.wait_for_timeout(3500)
        res["consult"] = await pg.evaluate("""() => { const s=document.getElementById('consultSheet'), i=document.getElementById('consultInput');
            return {open: s && !s.hidden, name: document.getElementById('consultName').textContent.trim(),
                    hint: document.getElementById('consultHint') && document.getElementById('consultHint').textContent.trim(),
                    ph: i && i.placeholder, msgs: document.querySelectorAll('#consultMsgs .consult-msg').length,
                    meta: (document.getElementById('consultMeta')||{}).textContent}; }""")
        await pg.screenshot(path=f"{OUT}/{tag}-03-consult.png")
        await pg.keyboard.press("Escape")
        await pg.wait_for_timeout(1200)
        dlg = pg.locator("text=종료")
        if await pg.locator('button:has-text("상담 종료 및 정산 기록")').count() and res.get("consult", {}).get("open"):
            pass
        # close without ending: press x (completes);
    res["errors"] = errs
    res["reqfail"] = [r for r in reqfail if "favicon" not in r]
    print(json.dumps({"vp": tag, **res}, ensure_ascii=False))
    await pg.close()

async def notfound(b, tag):
    pg = await b.new_page(viewport={"width": 390, "height": 844})
    r = await pg.goto(BASE + "/404.html", wait_until="networkidle")
    await pg.wait_for_timeout(800)
    info = await pg.evaluate("""() => ({h1: document.querySelector('h1') && document.querySelector('h1').textContent.trim(),
        links: [...document.querySelectorAll('.nf-actions a')].map(a=>a.textContent.trim()),
        overflow: document.documentElement.scrollWidth - document.documentElement.clientWidth})""")
    await pg.screenshot(path=f"{OUT}/{tag}-04-404.png")
    print(json.dumps({"404": {"status": r.status if r else None, **info}}, ensure_ascii=False))
    await pg.close()

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await page_checks(b, 1440, 900, "desktop")
        await page_checks(b, 390, 844, "mobile")
        await notfound(b, "mobile")
        await b.close()

asyncio.run(main())
