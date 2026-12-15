"""라이브 검증 — pro.aidodo.kr [내 피클·AI 비서에 PRO 연결] (1440×900 · 390×844).

  python3 tools/qa_connect_live.py

· 첫 화면 버튼 노출 · 시트 열기/닫기(☰ 메뉴·X·바탕) · 상태 배지 · 안내문 필수 항목
· [안내문 복사] → 클립보드 실제 값이 안내문과 일치 · English 토글
· 가로 넘침 0 · 콘솔·페이지 오류 0 · 실패 요청 0
· downloads/pro-fix-390.png · downloads/pro-fix-1440.png · screenshots/live-connect-*
"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json
from playwright.async_api import async_playwright

ROOT = "/workspace/work/pro-aidodo"
SHOTS = os.path.join(ROOT, "screenshots")
DOWN = "/workspace/downloads"
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
LIVE = "https://pro.aidodo.kr/?lang=ko"

REQUIRED = ["https://pro.aidodo.kr", "https://api.aidodo.kr/mcp", "가족", "반려동물",
            "aidodo_list_services", "cloud.aidodo.kr/account", "둘러보기만", "MCP Streamable HTTP"]


async def run(b, w, h, tag):
    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                              locale="ko-KR", service_workers="block",
                              permissions=["clipboard-read", "clipboard-write"])
    page = await ctx.new_page()
    errs, failed = [], []
    page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    page.on("console", lambda m: errs.append("console.error: " + m.text[:180]) if m.type == "error" else None)
    page.on("requestfailed", lambda r: failed.append(r.url[:120] + " :: " + str(r.failure)))
    out = {}
    r = await page.goto(LIVE, wait_until="domcontentloaded")
    out["status"] = r.status if r else None
    await page.wait_for_timeout(2200)
    out["title"] = await page.title()
    out["hero_button"] = await page.evaluate(
        "(()=>{const e=document.getElementById('connectOpen'); if(!e) return null; const r=e.getBoundingClientRect();"
        "return {w:Math.round(r.width),h:Math.round(r.height),top:Math.round(r.top),text:e.innerText.replace(/\\s+/g,' ').trim(),"
        "inView:r.top>=0&&r.bottom<=window.innerHeight};})()")
    out["overflow_market"] = await page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    out["cards"] = await page.evaluate("document.querySelectorAll('#mktGrid .mkt-card').length")
    out["chips"] = await page.evaluate("document.querySelectorAll('.hm-chips .cat-tab').length")

    # 첫 화면 전체(버튼 포함) 캡처
    await page.screenshot(path=f"{SHOTS}/live-connect-{tag}-0-hero.png")

    await page.click("#connectOpen")
    await page.wait_for_timeout(600)
    out["sheet_open"] = await page.evaluate("!document.getElementById('connectSheet').hidden")
    out["state"] = await page.evaluate("[document.getElementById('ccState').getAttribute('data-state'), document.getElementById('ccStateK').textContent.trim()]")
    txt = await page.evaluate("document.getElementById('ccText').value")
    out["text_len"] = len(txt)
    out["missing"] = [k for k in REQUIRED if k not in txt]
    out["sheet_box"] = await page.evaluate(
        "(()=>{const b=document.querySelector('#connectSheet .sheet-box').getBoundingClientRect();"
        "return {top:Math.round(b.top),bottom:Math.round(b.bottom),vh:window.innerHeight};})()")
    out_over = await page.evaluate("(()=>{const b=document.querySelector('#connectSheet .sheet-box'); return b.scrollWidth-b.clientWidth;})()")
    out["overflow_sheet"] = out_over
    await page.screenshot(path=f"{SHOTS}/live-connect-{tag}-1-sheet.png")
    if tag == "390":
        await page.screenshot(path=f"{DOWN}/pro-fix-390.png")
    if tag == "1440":
        await page.screenshot(path=f"{DOWN}/pro-fix-1440.png")

    await page.click("#ccCopy")
    await page.wait_for_timeout(800)
    clip = await page.evaluate("navigator.clipboard.readText()")
    out["clip_len"] = len(clip)
    out["clip_matches"] = clip == txt
    out["toast"] = await page.evaluate("(()=>{const t=document.querySelector('.toast'); return t?t.textContent.trim():null;})()")

    await page.click('[data-cc-lang="en"]')
    await page.wait_for_timeout(300)
    entxt = await page.evaluate("document.getElementById('ccText').value")
    out["en_len"] = len(entxt)
    out["en_endpoint"] = "https://api.aidodo.kr/mcp" in entxt
    out["en_no_hangul"] = not any("\uac00" <= c <= "\ud7a3" for c in entxt)
    await page.click("#ccCopy")
    await page.wait_for_timeout(600)
    out["clip_en_matches"] = (await page.evaluate("navigator.clipboard.readText()")) == entxt
    await page.screenshot(path=f"{SHOTS}/live-connect-{tag}-2-en.png")

    await page.click("#connectClose")
    await page.wait_for_timeout(300)
    out["closed_x"] = await page.evaluate("document.getElementById('connectSheet').hidden")

    await page.click("#sideToggle")
    await page.wait_for_timeout(600)
    await page.screenshot(path=f"{SHOTS}/live-connect-{tag}-3-menu.png")
    await page.click("#connectMenu")
    await page.wait_for_timeout(700)
    out["menu_opens"] = await page.evaluate("!document.getElementById('connectSheet').hidden")
    await page.mouse.click(w // 2, 5)
    await page.wait_for_timeout(400)
    out["backdrop_closes"] = await page.evaluate("document.getElementById('connectSheet').hidden")

    # 회귀 — 검색·가족 보관함 열기
    await page.fill("#mktSearch", "지방세")
    await page.wait_for_timeout(400)
    out["search_hits"] = await page.evaluate("document.querySelectorAll('#mktGrid .mkt-card:not([hidden])').length")
    await page.fill("#mktSearch", "")
    await page.evaluate("location.hash='drawer'")
    await page.wait_for_timeout(900)
    out["drawer_lock_shown"] = await page.evaluate("(()=>{const e=document.getElementById('shelfLocked'); return !!e && !e.hidden;})()")
    await page.evaluate("location.hash='market'")
    await page.wait_for_timeout(600)
    out["overflow_end"] = await page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    out["errors"] = errs
    out["failed"] = failed
    await ctx.close()
    return out


async def main():
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for w, h, tag in [(390, 844, "390"), (1440, 900, "1440")]:
            res[tag] = await run(b, w, h, tag)
        await b.close()
    print(json.dumps(res, ensure_ascii=False, indent=2))


asyncio.run(main())
