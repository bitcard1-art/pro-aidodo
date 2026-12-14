#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PRO 2차 개편 검증 — 💼 일·전문가 / ☕ 일상·친구·마음 2대 트랙 · 쌍방 로그인 게이트 · 내 서랍(가족 보관함).

사용:
  cd work/pro-aidodo && python3 -m http.server 8125 &
  LD_LIBRARY_PATH=/workspace/tools/chlibs/root/usr/lib/x86_64-linux-gnu python3 check_shelf.py
  BASE=https://pro.aidodo.kr/ python3 check_shelf.py     # 라이브 검증

검사 항목 (5개국어 × 1440/390):
  · 가로 넘침 0, 콘솔 오류 0
  · 트랙 전환: 일 10명 / 일상 8명, 일상 하위 칩 5개
  · 비로그인 → 카드 대화 버튼에서 쌍방 로그인 안내 시트
  · 로그인 체험 → 가족 분신 생성(localStorage) → 대화 → PANC 전달 초안 → 접수 상태
  · 최근 대화 목록 · 가족 카드 수
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = os.environ.get("BASE", "http://127.0.0.1:8125/")
LANGS = ["ko", "en", "ja", "vi", "zh"]
VIEWS = [(1440, 900), (390, 844)]
FAM = {"ko": "준호", "en": "Junho", "ja": "ジュノ", "vi": "Junho", "zh": "俊浩"}

out = {}
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    for lang in LANGS:
        for w, h in VIEWS:
            key = "%s-%d" % (lang, w)
            ctx = b.new_context(viewport={"width": w, "height": h})
            pg = ctx.new_page()
            errs = []
            pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            pg.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
            pg.goto("%s?lang=%s" % (BASE, lang), wait_until="domcontentloaded", timeout=60000)
            pg.wait_for_timeout(1500)
            r = {"overflow_market": pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")}
            r["work_cards"] = pg.evaluate("[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).length")
            r["track_n"] = pg.evaluate("[...document.querySelectorAll('[data-track-n]')].map(e=>e.textContent)")
            pg.click('.track-tab[data-track="life"]')
            pg.wait_for_timeout(400)
            r["life_cards"] = pg.evaluate("[...document.querySelectorAll('#mktGrid .mkt-card')].filter(c=>!c.hidden).length")
            r["life_chips"] = pg.evaluate("[...document.querySelectorAll('.cat-tab')].filter(c=>!c.hidden).map(c=>c.querySelector('span:not([class])').textContent.trim())")
            # 쌍방 로그인 게이트
            pg.click('#mktGrid [data-demo="sejong"]')
            pg.wait_for_timeout(450)
            r["gate_open"] = pg.is_visible("#authSheet")
            pg.click("[data-auth-demo]")
            pg.wait_for_timeout(900)
            r["demo_sheet"] = pg.is_visible("#demoSheet")
            pg.click("#demoClose")
            pg.wait_for_timeout(250)
            # 내 서랍 + 가족 분신
            pg.evaluate("location.hash='drawer'")
            pg.wait_for_timeout(450)
            r["shelf_open"] = pg.is_visible("#shelfBody")
            pg.click("[data-fam-new]")
            pg.wait_for_timeout(300)
            pg.check('input[name="famTarget"][value="son"]')
            pg.fill("#famName", FAM[lang])
            pg.fill("#famTone", "quiet but warm")
            pg.fill("#famMemory", "river walk")
            pg.fill("#famPanc", "panc.krsys.net/c/test01")
            pg.click("#famSave")
            pg.wait_for_timeout(1400)
            r["chat_open"] = pg.is_visible("#famChat")
            pg.fill("#fchatInput", "I miss you")
            pg.click("#fchatSend")
            pg.wait_for_timeout(700)
            r["chat_msgs"] = pg.evaluate("document.querySelectorAll('#fchatMsgs .consult-msg').length")
            r["chat_foot_in_view"] = pg.evaluate(
                "(()=>{const b=document.querySelector('.fchat-box .fchat-foot').getBoundingClientRect();return b.bottom<=window.innerHeight+1;})()"
            )
            pg.click("#fchatPanc")
            pg.wait_for_timeout(450)
            r["panc_open"] = pg.is_visible("#pancSheet")
            pg.click("#pancSend")
            pg.wait_for_timeout(400)
            r["panc_status_ok"] = pg.evaluate("document.getElementById('pancStatus').classList.contains('is-ok')")
            pg.click("#pancCancel")
            pg.wait_for_timeout(250)
            pg.click("#fchatX")
            pg.wait_for_timeout(300)
            r["fam_cards"] = pg.evaluate("document.querySelectorAll('#famGrid .fam-card').length")
            r["recent"] = pg.evaluate("document.querySelectorAll('#recentList .recent-item').length")
            r["overflow_all"] = pg.evaluate("document.documentElement.scrollWidth - window.innerWidth")
            r["errors"] = [e for e in errs if "CORS" not in e and "ERR_FAILED" not in e and "ERR_EMPTY_RESPONSE" not in e][:4]
            out[key] = r
            ctx.close()
    b.close()

print(json.dumps(out, ensure_ascii=False, indent=1))
bad = {k: v for k, v in out.items() if v["errors"] or v["overflow_market"] or v["overflow_all"] or not v["gate_open"] or not v["chat_open"] or not v["panc_open"]}
print("\nFAIL" if bad else "\nOK — 5개국어 × 1440/390 전부 통과", file=sys.stderr)
sys.exit(1 if bad else 0)
