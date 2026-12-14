#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""입점 자격(#who) 멈춤 수정 · 자격증·증명서 제출(#preview) 로컬 검증 (모바일 390px).

· #who: mailto 없음 / 「입점 신청 · 서류 제출하기」→ #preview 이동 / 「AI 상담으로 문의하기」 멈춤 없음
· #preview: 자격 정보 칸 + 파일 첨부 UI, 고해상도 사진 자동 축소(≤1.5MB), 3장 제한, 삭제,
            사업자·면허 필수 검증, /v1/pro/experts/apply payload(certInfo·certFiles) 확인
· 콘솔 에러 0 · 가로 넘침 없음
"""
import http.server, io, json, os, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
PORT = 8811
os.makedirs(OUT, exist_ok=True)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=ROOT, **k)

    def log_message(self, *a):
        pass


socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Quiet)
srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
time.sleep(0.4)
BASE = f"http://127.0.0.1:{PORT}/index.html"

from playwright.sync_api import sync_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
RESULT = {"who": {}, "preview": {}, "console": [], "overflow": {}}


def make_jpeg(path, w=3000, h=2200):
    """휴대폰 사진처럼 큰 JPEG (수 MB)"""
    try:
        from PIL import Image
    except Exception:
        Image = None
    if Image is None:
        with open(path, "wb") as f:
            f.write(b"\xff\xd8\xff\xe0" + os.urandom(3 * 1024 * 1024) + b"\xff\xd9")
        return
    img = Image.new("RGB", (w, h))
    px = img.load()
    for y in range(0, h, 4):
        for x in range(0, w, 4):
            c = ((x * 7 + y * 13) % 256, (x * 3) % 256, (y * 5) % 256)
            for dy in range(4):
                for dx in range(4):
                    if x + dx < w and y + dy < h:
                        px[x + dx, y + dy] = c
    img.save(path, "JPEG", quality=95)


def make_pdf(path):
    body = b"%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n"
    with open(path, "wb") as f:
        f.write(body)


jpg_path = os.path.join(ROOT, "qa_cert_photo.jpg")
pdf_path = os.path.join(ROOT, "qa_cert_license.pdf")
make_jpeg(jpg_path)
make_pdf(pdf_path)
print("photo bytes:", os.path.getsize(jpg_path), "pdf bytes:", os.path.getsize(pdf_path))

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    ctx = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
    page = ctx.new_page()
    # CS 상담 위젯은 라이브 의존 — 로컬 폼 검증에서는 막아 폼 조작이 가려지지 않게 한다(위젯 자체는 아래에서 따로 확인).
    page.route("**/widget.js", lambda r: r.abort())
    page.route("**cs.aidodo.kr/**", lambda r: r.abort())
    errs = []
    page.on("console", lambda m: errs.append(m.text[:240]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:240]))

    # ── #who ─────────────────────────────────────────
    page.goto(BASE + "#who", wait_until="domcontentloaded")
    page.wait_for_timeout(1200)
    RESULT["who"]["mailto_in_who"] = page.eval_on_selector_all(
        "#view-who a[href^='mailto:']", "els => els.length")
    RESULT["who"]["apply_label"] = page.inner_text("#whoApplyBtn").strip()
    RESULT["who"]["ask_label"] = page.inner_text("#whoAskBtn").strip()
    page.screenshot(path=os.path.join(OUT, "cert-who-390.png"), full_page=False)
    page.eval_on_selector(".who-cta", "el => el.scrollIntoView({block:'center'})")
    page.wait_for_timeout(500)
    page.screenshot(path=os.path.join(OUT, "cert-who-cta-390.png"))

    t0 = time.time()
    page.click("#whoApplyBtn")
    page.wait_for_timeout(700)
    RESULT["who"]["apply_hash"] = page.evaluate("location.hash")
    RESULT["who"]["preview_visible"] = page.evaluate("!document.getElementById('view-preview').hidden")
    RESULT["who"]["apply_ms"] = int((time.time() - t0) * 1000)

    # AI 상담 버튼 — 위젯이 없어도 멈추지 않고 안내로 떨어져야 한다
    page.goto(BASE + "#who", wait_until="domcontentloaded")
    page.wait_for_timeout(900)
    t1 = time.time()
    page.click("#whoAskBtn")
    page.wait_for_timeout(3600)
    RESULT["who"]["ask_responsive_ms"] = int((time.time() - t1) * 1000)
    RESULT["who"]["ask_reachable"] = page.evaluate(
        "!!(window.AIDODOCS && typeof window.AIDODOCS.open === 'function')")
    RESULT["who"]["ask_fallback_note"] = page.inner_text("#whoAskNote").strip()[:120]
    RESULT["who"]["ask_note"] = page.inner_text("#whoAskNote").strip()[:120]
    RESULT["who"]["still_who"] = page.evaluate("!document.getElementById('view-who').hidden")
    page.screenshot(path=os.path.join(OUT, "cert-who-ask-390.png"))

    # ── #preview ─────────────────────────────────────
    page.goto(BASE + "#preview", wait_until="domcontentloaded")
    page.wait_for_timeout(900)
    RESULT["preview"]["cert_input"] = page.eval_on_selector_all("#twinCertFile", "e => e.length")
    RESULT["preview"]["cert_info"] = page.eval_on_selector_all("#twinCertInfo", "e => e.length")

    # 큰 사진 첨부 → 자동 축소
    page.set_input_files("#twinCertFile", jpg_path)
    page.wait_for_timeout(2600)
    chips = page.eval_on_selector_all("#twinCertList .cert-chip", "els => els.map(e => e.innerText)")
    RESULT["preview"]["chips_after_photo"] = chips
    sizes = page.evaluate("(window.AIDODO_TWIN_CERT ? window.AIDODO_TWIN_CERT.files() : []).map(f => ({n:f.name,t:f.type,s:f.size}))")
    RESULT["preview"]["files_after_photo"] = sizes
    RESULT["preview"]["max_bytes"] = 1_500_000

    # PDF + 두 번째 사진 → 3장 채우고, 네 번째는 거절
    page.set_input_files("#twinCertFile", pdf_path)
    page.wait_for_timeout(1200)
    page.set_input_files("#twinCertFile", jpg_path)
    page.wait_for_timeout(2200)
    RESULT["preview"]["chip_count_3"] = page.eval_on_selector_all("#twinCertList .cert-chip", "e => e.length")
    page.set_input_files("#twinCertFile", pdf_path)
    page.wait_for_timeout(800)
    RESULT["preview"]["chip_count_after_4th"] = page.eval_on_selector_all("#twinCertList .cert-chip", "e => e.length")
    RESULT["preview"]["limit_msg"] = page.inner_text("#twinApplyMsg").strip()[:140]

    # CS 위젯이 클릭을 가로막는지 (실사용 판단)
    RESULT["preview"]["cs_host"] = page.evaluate('''() => {
      const h = document.querySelector('[data-aidodo-cs]');
      if (!h) return null;
      const r = h.getBoundingClientRect();
      const cs = getComputedStyle(h);
      return {w: Math.round(r.width), h: Math.round(r.height), x: Math.round(r.x), y: Math.round(r.y), pe: cs.pointerEvents, pos: cs.position};
    }''')

    # 삭제 버튼 (칩을 화면 가운데로 올린 뒤 실제 클릭)
    page.eval_on_selector("#twinCertList .cert-del", "el => el.scrollIntoView({block:'center'})")
    page.wait_for_timeout(300)
    page.eval_on_selector("#twinCertList .cert-del", "el => el.click()")
    page.wait_for_timeout(400)
    RESULT["preview"]["chip_count_after_del"] = page.eval_on_selector_all("#twinCertList .cert-chip", "e => e.length")

    page.screenshot(path=os.path.join(OUT, "cert-preview-390.png"), full_page=False)
    RESULT["overflow"]["preview"] = page.evaluate(
        "({doc: document.documentElement.scrollWidth, win: window.innerWidth})")

    # 사업자 전문가 + 자격 정보 없음 → 접수 거절 안내
    page.check("input[name='twinWho'][value='biz']")
    page.fill("#twinName", "도배 기술자 홍길동")
    page.fill("#twinKnow", "현장 사진 6장이면 견적표를 만듭니다. 12년 경력.")
    page.fill("#twinPrice", "30000")
    page.check("#twinAgree")
    # 남은 서류 모두 삭제
    while page.eval_on_selector_all("#twinCertList .cert-del", "e => e.length"):
        page.eval_on_selector("#twinCertList .cert-del", "el => el.click()")
        page.wait_for_timeout(200)
    captured = {}
    page.route("**/v1/pro/experts/apply", lambda route: captured.__setitem__("body", json.loads(route.request.post_data or "{}")) or route.fulfill(
        status=201, content_type="application/json",
        body=json.dumps({"ok": True, "expert": {"slug": "qa-cert", "status": "pending", "certFileCount": 2}})))
    page.click("#twinApply")
    page.wait_for_timeout(500)
    RESULT["preview"]["biz_no_doc_msg"] = page.inner_text("#twinApplyMsg").strip()[:160]
    RESULT["preview"]["biz_no_doc_posted"] = "body" in captured

    # 자격 정보 + 서류 2장 → 정상 접수
    page.fill("#twinCertInfo", "사업자등록번호 123-45-67890 · 도배·실내장식")
    page.set_input_files("#twinCertFile", [jpg_path, pdf_path])
    page.wait_for_timeout(3200)
    page.click("#twinApply")
    page.wait_for_timeout(1800)
    body = captured.get("body") or {}
    RESULT["preview"]["payload_keys"] = sorted(body.keys())
    RESULT["preview"]["payload_certInfo"] = body.get("certInfo")
    RESULT["preview"]["payload_verifyType"] = body.get("verifyType")
    pf = body.get("certFiles") or []
    RESULT["preview"]["payload_files"] = [{"name": f.get("name"), "type": f.get("type"), "size": f.get("size"),
                                           "dataUrl_head": (f.get("dataUrl") or "")[:30],
                                           "bytes": len((f.get("dataUrl") or ""))} for f in pf]
    RESULT["preview"]["payload_files_ok"] = all(
        (f.get("dataUrl") or "").startswith("data:image/") or (f.get("dataUrl") or "").startswith("data:application/pdf")
        for f in pf)
    RESULT["preview"]["success_msg"] = page.inner_text("#twinApplyMsg").strip()[:200]
    RESULT["preview"]["apply_btn_text"] = page.inner_text("#twinApply").strip()
    page.screenshot(path=os.path.join(OUT, "cert-preview-done-390.png"))

    # ── 앱(웹뷰) 시뮬레이션: Android WebView UA + mailto 가로채기 ──
    WV_UA = ("Mozilla/5.0 (Linux; Android 14; SM-S918N Build/UP1A.231005.007; wv) "
             "AppleWebKit/537.36 (KHTML, like Gecko) Version/4.0 Chrome/120.0.0.0 Mobile Safari/537.36")
    ctx3 = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, user_agent=WV_UA)
    page2 = ctx3.new_page()
    page2.route("**/widget.js", lambda r: r.abort())
    page2.goto(BASE + "#packages", wait_until="domcontentloaded")
    page2.wait_for_timeout(1200)
    RESULT["webview"] = {}
    RESULT["webview"]["ua_wv"] = page2.evaluate("navigator.userAgent.includes('; wv)')")
    RESULT["webview"]["in_app"] = page2.evaluate("!!window.AIDODO_IN_APP")
    RESULT["webview"]["has_mailto_helper"] = page2.evaluate("typeof window.AIDODO_MAILTO === 'function'")
    href_before = page2.evaluate("location.href")
    pos_before = page2.evaluate("scrollY")
    # 패키지 폼의 '메일로도 보내기' — 실제 클릭(앵커)
    page2.eval_on_selector("#mailBtn", "el => { el.setAttribute('href','mailto:ydlee@krsys.net?subject=test&body=testbody'); el.scrollIntoView({block:'center'}); }")
    page2.wait_for_timeout(300)
    try:
        page2.click("#mailBtn", timeout=4000)
    except Exception as e:
        page2.eval_on_selector("#mailBtn", "el => el.click()")
    page2.wait_for_timeout(900)
    RESULT["webview"]["href_unchanged"] = page2.evaluate("location.href") == href_before
    RESULT["webview"]["still_on_page"] = page2.evaluate("!!document.getElementById('proForm')")
    RESULT["webview"]["toast"] = page2.evaluate(
        "Array.from(document.querySelectorAll('#toastWrap .toast')).map(e => e.innerText).join(' | ')")[:200]
    RESULT["webview"]["clipboard_after"] = page2.evaluate(
        "navigator.clipboard.readText ? 'api' : 'legacy'")
    page2.screenshot(path=os.path.join(OUT, "cert-webview-mailto-390.png"))

    # 데모 시트의 '대기 접수'도 같은 길
    RESULT["webview"]["helper_returns"] = page2.evaluate(
        "window.AIDODO_MAILTO('mailto:ydlee@krsys.net?subject=x&body=y', 'body text')")
    ctx3.close()

    # ── 위젯이 있는 실제 환경: 「AI 상담으로 문의하기」가 도리 창을 여는지 ──
    ctx2 = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    p2 = ctx2.new_page()
    p2.goto(BASE + "#who", wait_until="domcontentloaded")
    p2.wait_for_timeout(3500)
    RESULT["widget"] = {"reachable": p2.evaluate("!!(window.AIDODOCS && typeof window.AIDODOCS.open === 'function')")}
    if RESULT["widget"]["reachable"]:
        p2.eval_on_selector("#whoAskBtn", "el => el.click()")
        p2.wait_for_timeout(1200)
        RESULT["widget"]["panel_open"] = p2.evaluate("""() => {
          const h = document.querySelector('[data-aidodo-cs]');
          const sr = h && h.shadowRoot;
          if (!sr) return null;
          const pan = sr.querySelector('.panel');
          if (!pan) return null;
          const r = pan.getBoundingClientRect();
          const cs = getComputedStyle(pan);
          return {cls: String(pan.className), open: pan.classList.contains('open'), w: Math.round(r.width), h: Math.round(r.height), display: cs.display, visibility: cs.visibility, opacity: cs.opacity};
        }""")
        p2.screenshot(path=os.path.join(OUT, "cert-who-dori-390.png"))
    ctx2.close()

    RESULT["console"] = [e for e in errs if "favicon" not in e][:10]
    ctx.close()
    b.close()

for f in (jpg_path, pdf_path):
    try:
        os.remove(f)
    except OSError:
        pass

print(json.dumps(RESULT, ensure_ascii=False, indent=2))
