"""로컬 검증 — pro.aidodo.kr [내 피클·AI 비서에 PRO 연결] 버튼·안내 시트·원클릭 복사.

  python3 tools/qa_connect_local.py            # 로컬 http://127.0.0.1:8137
  python3 tools/qa_connect_local.py --live     # 라이브 https://pro.aidodo.kr

· 1440×900 · 390×844 — 첫 화면 버튼 노출 · 가로 넘침 0 · 콘솔 오류 0
· 시트: 상태 배지(둘러보기만/로그인 체험/통합 로그인됨) · 안내문 본문 필수 항목 · 복사 → 클립보드 실제 값
· 영어 토글 · ☰ 메뉴 항목 · 닫기(X·바탕·닫기 버튼) · 언어 전환 후 문구
"""
import os
os.environ["LD_LIBRARY_PATH"] = "/workspace/.libs/ext/usr/lib/x86_64-linux-gnu"
import asyncio, json, sys, subprocess, time, socket
from playwright.async_api import async_playwright

ROOT = "/workspace/work/pro-aidodo"
OUT = os.path.join(ROOT, "screenshots")
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
LIVE = "--live" in sys.argv
BASE = "https://pro.aidodo.kr" if LIVE else "http://127.0.0.1:8137"
TAG = "live" if LIVE else "local"

REQUIRED = [
    "https://pro.aidodo.kr",
    "https://api.aidodo.kr/mcp",
    "가족",
    "반려동물",
    "aidodo_list_services",
    "cloud.aidodo.kr/account",
    "둘러보기만",
]


async def one(b, w, h, lang="ko"):
    label = f"{w}"
    out = {}
    ctx = await b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2,
                              locale="ko-KR", service_workers="block",
                              permissions=["clipboard-read", "clipboard-write"])
    page = await ctx.new_page()
    errs, failed = [], []
    page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    page.on("console", lambda m: errs.append("console.error: " + m.text[:180]) if m.type == "error" else None)
    page.on("requestfailed", lambda r: failed.append(r.url[:120] + " :: " + str(r.failure)))
    r = await page.goto(f"{BASE}/?lang={lang}", wait_until="domcontentloaded")
    out["status"] = r.status if r else None
    await page.wait_for_timeout(1800)

    out["overflow_hero"] = await page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    out["btn_visible"] = await page.evaluate(
        "(()=>{const e=document.getElementById('connectOpen'); if(!e) return null; const r=e.getBoundingClientRect();"
        " return {w:Math.round(r.width), h:Math.round(r.height), top:Math.round(r.top), text:e.innerText.replace(/\\s+/g,' ').trim()};})()")
    out["btn_in_view"] = await page.evaluate("document.getElementById('connectOpen').getBoundingClientRect().bottom <= window.innerHeight")

    # 열기
    await page.click("#connectOpen")
    await page.wait_for_timeout(500)
    out["open"] = await page.evaluate("!document.getElementById('connectSheet').hidden")
    out["state"] = await page.evaluate("document.getElementById('ccState').getAttribute('data-state')")
    out["state_k"] = await page.evaluate("document.getElementById('ccStateK').textContent.trim()")
    txt = await page.evaluate("document.getElementById('ccText').value")
    out["text_len"] = len(txt)
    out["missing"] = [k for k in REQUIRED if k not in txt]
    out["text_scroll_ok"] = await page.evaluate(
        "(()=>{const t=document.getElementById('ccText'); return t.scrollHeight>=t.clientHeight;})()")
    out["sheet_in_viewport"] = await page.evaluate(
        "(()=>{const b=document.querySelector('#connectSheet .sheet-box').getBoundingClientRect();"
        " return {top:Math.round(b.top), bottom:Math.round(b.bottom), h:Math.round(b.height), vh:window.innerHeight};})()")
    out["overflow_sheet"] = await page.evaluate(
        "(()=>{const b=document.querySelector('#connectSheet .sheet-box'); return b.scrollWidth - b.clientWidth;})()")
    await page.screenshot(path=f"{OUT}/conn-{TAG}-{label}-1-sheet.png")

    # 복사 (한국어)
    await page.click("#ccCopy")
    await page.wait_for_timeout(700)
    clip = await page.evaluate("navigator.clipboard.readText()")
    out["clip_len"] = len(clip)
    out["clip_head"] = clip[:60]
    out["clip_is_ko_text"] = clip == txt
    out["toast"] = await page.evaluate("(()=>{const t=document.querySelector('.toast'); return t?t.textContent.trim():null;})()")

    # English 토글
    await page.click('[data-cc-lang="en"]')
    await page.wait_for_timeout(300)
    entxt = await page.evaluate("document.getElementById('ccText').value")
    out["en_len"] = len(entxt)
    out["en_has_endpoint"] = "https://api.aidodo.kr/mcp" in entxt
    out["en_no_hangul"] = not any("\uac00" <= ch <= "\ud7a3" for ch in entxt)
    await page.click("#ccCopy")
    await page.wait_for_timeout(600)
    out["clip_en_ok"] = (await page.evaluate("navigator.clipboard.readText()")) == entxt
    await page.screenshot(path=f"{OUT}/conn-{TAG}-{label}-2-sheet-en.png")

    # 닫기 (X)
    await page.click("#connectClose")
    await page.wait_for_timeout(300)
    out["closed_x"] = await page.evaluate("document.getElementById('connectSheet').hidden")
    out["body_unlocked"] = await page.evaluate("!document.body.hasAttribute('data-sheet')")

    # ☰ 메뉴로 열기
    await page.click("#sideToggle")
    await page.wait_for_timeout(500)
    out["menu_item"] = await page.evaluate(
        "(()=>{const e=document.getElementById('connectMenu'); if(!e) return null; const r=e.getBoundingClientRect();"
        " return {text:e.innerText.replace(/\\s+/g,' ').trim(), visible:r.height>0};})()")
    await page.screenshot(path=f"{OUT}/conn-{TAG}-{label}-0-menu.png")
    await page.click("#connectMenu")
    await page.wait_for_timeout(700)
    out["menu_opens_sheet"] = await page.evaluate("!document.getElementById('connectSheet').hidden")
    out["drawer_closed"] = await page.evaluate(
        "(()=>{const d=document.getElementById('sideDrawer'); return !d || d.getAttribute('aria-hidden')==='true' || !d.classList.contains('is-open');})()")
    # 바탕 클릭으로 닫기
    await page.mouse.click(w // 2, 6)
    await page.wait_for_timeout(400)
    out["closed_backdrop"] = await page.evaluate("document.getElementById('connectSheet').hidden")

    # 회귀 — 첫 화면 카드·칩·검색
    out["cards"] = await page.evaluate("document.querySelectorAll('#mktGrid .mkt-card').length")
    out["chips"] = await page.evaluate("document.querySelectorAll('.hm-chips .cat-tab').length")
    await page.fill("#mktSearch", "지방세")
    await page.wait_for_timeout(400)
    out["search_hits"] = await page.evaluate("document.querySelectorAll('#mktGrid .mkt-card:not([hidden])').length")
    await page.fill("#mktSearch", "")
    await page.wait_for_timeout(300)

    out["errors"] = errs
    out["failed"] = [f for f in failed if "favicon" not in f]
    await ctx.close()
    return label, out


def ensure_server():
    """로컬 검증이면 이 프로세스가 직접 정적 서버를 띄운다(셸 백그라운드 프로세스는 유지되지 않음)."""
    if LIVE:
        return None
    s = socket.socket(); s.settimeout(0.6)
    try:
        s.connect(("127.0.0.1", 8137)); s.close(); return None
    except Exception:
        s.close()
    proc = subprocess.Popen([sys.executable, "-m", "http.server", "8137", "--bind", "127.0.0.1"],
                            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(40):
        time.sleep(0.1)
        t = socket.socket(); t.settimeout(0.4)
        try:
            t.connect(("127.0.0.1", 8137)); t.close(); return proc
        except Exception:
            t.close()
    return proc


async def main():
    srv = ensure_server()
    res = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        for w, h in [(390, 844), (1440, 900)]:
            k, v = await one(b, w, h)
            res[k] = v
        # 언어 전환 확인 (en)
        k, v = await one(b, 390, 844, lang="en")
        res["390-en"] = v
        await b.close()
    if srv:
        srv.terminate()
    print(json.dumps(res, ensure_ascii=False, indent=2))


asyncio.run(main())
