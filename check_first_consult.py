#!/usr/bin/env python3
"""첫 상담 개편 · 상품 비교표 · Showcase 입구 검증 (로컬/라이브 공용).

사용:
  python3 check_first_consult.py            # 로컬 http://127.0.0.1:8161
  python3 check_first_consult.py --live     # https://pro.aidodo.kr
"""
import json
import sys
from playwright.sync_api import sync_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = "https://pro.aidodo.kr" if "--live" in sys.argv else "http://127.0.0.1:8161"
SHOT = "/workspace/work/pro-aidodo/screenshots/first-consult"
TAG = "live" if "--live" in sys.argv else "local"
import os
os.makedirs(SHOT, exist_ok=True)

out = {}

EXPERT = {"id": "e1", "slug": "lino", "displayName": "작가 리노(Lino) · 이영도",
          "roleTitle": "AX 경영진단 · 케이알시스 창업자·의장", "category": "ax",
          "categoryLabel": "AX · 경영진단", "bio": "업무 하나를 네 쪽 진단서로 쪼개는 AI 분신입니다.",
          "summary": "4쪽 AX 경영진단 리포트 · 24시간 이내 이메일 납품 · $149 (1차 소견 무료)",
          "verifyType": "business", "verifyLabel": "사업자 인증", "rateMode": "time",
          "rateModeLabel": "시간 단위(10분)", "rateUnitLabel": "10분", "rateAmount": 0,
          "rateText": "상담 무료", "currency": "KRW", "live": True}

# 실제 API가 지금 보내는 '네 가지만' 오프너 — 이게 화면에서 바뀌는지 본다.
RIGID = ("작가 리노(Lino) · 이영도의 AI 분신입니다.\n\n요금은 상담 무료입니다. 먼저 네 가지만 확인하겠습니다.\n"
         "1) 범위 — 어디까지 진행할까요?\n2) 기한 — 언제까지 필요하세요?\n"
         "3) 자료 — 사진·문서·수치 중 무엇을 주실 수 있나요?\n4) 진행 방식 — 문서로 받으면 되나요, 통화가 필요하신가요?")


def mock(route, request):
    u = request.url
    if "/v1/pro/experts" in u and request.method == "GET":
        route.fulfill(status=200, content_type="application/json",
                      body=json.dumps({"ok": True, "count": 1, "experts": [EXPERT]}, ensure_ascii=False))
    elif "/v1/pro/consultations" in u and request.method == "POST" and u.rstrip("/").endswith("consultations"):
        route.fulfill(status=201, content_type="application/json", body=json.dumps({
            "ok": True, "token": "t1",
            "consultation": {"id": "c1", "startedAt": "2026-12-13T00:00:00.000Z", "rateMode": "time",
                             "rateAmount": 0, "currency": "KRW", "mode": "demo"},
            "expert": EXPERT, "messages": [{"role": "expert", "content": RIGID}], "notice": ""}, ensure_ascii=False))
    elif "/messages" in u and request.method == "POST":
        body = json.loads(request.post_data or "{}")
        route.fulfill(status=200, content_type="application/json", body=json.dumps({
            "ok": True, "replySource": "mock",
            "messages": [{"role": "expert", "content": "(mock) " + (body.get("message") or "")[:40] + " — 범위를 확인했습니다."}]},
            ensure_ascii=False))
    elif "/complete" in u:
        route.fulfill(status=200, content_type="application/json", body=json.dumps({
            "ok": True, "summary": {"elapsedSeconds": 12, "units": 1, "unitLabel": "10분", "unitPrice": 0,
                                     "grossAmount": 0, "currency": "KRW", "billingStatus": "skipped",
                                     "billingNote": "free_consultation"}, "notice": ""}, ensure_ascii=False))
    else:
        route.continue_()


def hscroll(page):
    return page.evaluate("document.documentElement.scrollWidth - window.innerWidth")


def run():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME)
        for label, w, h in (("1440", 1440, 900), ("390", 390, 844)):
            ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
            page = ctx.new_page()
            if "--live" not in sys.argv:
                page.route("**/v1/pro/**", mock)
            errs, bad = [], []
            page.on("console", lambda m: errs.append(m.text[:220]) if m.type == "error" else None)
            page.on("response", lambda r: bad.append((r.status, r.url[:110])) if r.status >= 400 else None)
            page.goto(BASE + "/?lang=ko", wait_until="networkidle", timeout=60000)
            r = {"overflow_market": hscroll(page), "errors": errs, "bad": bad}

            # 1) 첫 상담 드로어
            page.evaluate("window.AIDODO_OPEN_CONSULT && window.AIDODO_OPEN_CONSULT('lino')")
            page.wait_for_selector("#consultStart:not([hidden])", timeout=20000)
            page.wait_for_timeout(1200)
            r["fee_visible"] = page.is_visible("#consultFee")
            r["fee_text"] = page.inner_text("#consultFee")[:160]
            r["chips"] = page.eval_on_selector_all(".cs-chip", "els=>els.map(e=>e.textContent.trim())")
            r["intro"] = page.inner_text("#consultMsgs")[:200]
            r["opener_4q"] = "먼저 네 가지만" in page.inner_text("#consultMsgs")
            r["overflow_drawer"] = page.evaluate(
                "(()=>{const b=document.querySelector('.consult-box');return b? b.scrollWidth-b.clientWidth : -1;})()")
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-01-start.png")

            # 요금·상한 미리보기 펼치기
            page.click("#csPay summary")
            page.wait_for_timeout(250)
            r["pay_rows"] = page.eval_on_selector_all("#csPay li", "els=>els.map(e=>e.textContent.trim())")
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-02-fee.png")

            # 2) 칩 선택 → 1차 소견 카드
            page.click('.cs-chip[data-chip="quote"]')
            page.wait_for_selector(".cc[data-card='quote']", timeout=8000)
            page.wait_for_timeout(400)
            card = page.inner_text(".cc[data-card='quote']")
            r["card"] = card[:600]
            r["card_case"] = "케이알시스" in card
            r["card_has_2q"] = page.eval_on_selector_all(".cc[data-card='quote'] .cc-q li", "els=>els.length")
            r["start_hidden"] = page.evaluate("document.getElementById('consultStart').hidden")
            r["ans_btn_left"] = page.eval_on_selector(".cc[data-card='quote'] .cc-ans", "e=>e.innerText")
            r["drawer_overflow_after"] = page.evaluate(
                "(()=>{const b=document.querySelector('.consult-box');return b? b.scrollWidth-b.clientWidth : -1;})()")
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-03-card.png")

            # 3) 예시 답변 → API 응답
            msgs_before = page.eval_on_selector_all("#consultMsgs .consult-msg", "e=>e.length")
            page.click(".cc[data-card='quote'] .cc-ans button")
            page.wait_for_timeout(6000)
            msgs_after = page.eval_on_selector_all("#consultMsgs .consult-msg", "e=>e.length")
            r["msgs_before_after"] = [msgs_before, msgs_after]
            r["last_reply"] = page.eval_on_selector_all("#consultMsgs .consult-msg", "els=>els[els.length-1].innerText")[:300]
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-04-reply.png")
            page.keyboard.press("Escape")
            page.wait_for_timeout(1800)

            # 4) 상품 비교표
            page.evaluate("location.hash='#compare'")
            page.wait_for_timeout(700)
            r["compare_visible"] = page.is_visible("#compare")
            r.update({"overflow_compare": hscroll(page)})
            r["cmp_rows"] = page.eval_on_selector_all("#compare .prod-cmp tbody tr", "els=>els.length")
            r["cmp_first"] = page.inner_text("#compare .prod-cmp tbody tr:first-child")[:200]
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-05-compare.png", full_page=False)
            page.evaluate("document.querySelector('#compare').scrollIntoView()")
            page.wait_for_timeout(300)
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-05b-compare-table.png")

            # 5) Showcase 입구
            page.goto(BASE + "/?lang=ko&from=showcase&cases=12&ppr=1&name=%EC%9E%91%EA%B0%80%20%EB%A6%AC%EB%85%B8&field=AX",
                      wait_until="networkidle", timeout=60000)
            page.wait_for_timeout(500)
            r["sc_banner"] = page.is_visible("#scIn")
            r["sc_status"] = page.inner_text("#scInStatus")
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-06-showcase-banner.png")
            page.evaluate("location.hash='#preview'")
            page.wait_for_timeout(600)
            r["sc_card"] = page.is_visible("#scCard")
            page.evaluate("document.getElementById('scCard').scrollIntoView({block:'center'})")
            page.wait_for_timeout(400)
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-07a-sccard.png")
            page.click("#scFillBtn")
            page.wait_for_timeout(700)
            r["sc_name"] = page.input_value("#twinName")
            r["sc_cat"] = page.input_value("#twinCat")
            r["sc_know"] = page.input_value("#twinKnow")[:80]
            r["sc_say"] = page.inner_text("#scSay")
            r.update({"overflow_sc": hscroll(page)})
            page.screenshot(path=f"{SHOT}/{TAG}-{label}-07-showcase-fill.png")

            r["errors_all"] = errs
            r["bad_all"] = bad
            out[label] = r
            ctx.close()
        b.close()
    print(json.dumps(out, ensure_ascii=False, indent=1))


run()
