#!/usr/bin/env python3
"""100원 일상 분신 · 사람 인증 PANC · 검색(띄어쓰기 무시) 로컬 검증.

사용:
  cd work/pro-aidodo && python3 -m http.server 8125 &
  LD_LIBRARY_PATH=/workspace/tools/chlibs/root/usr/lib/x86_64-linux-gnu python3 check_micro_cards.py
"""
import json
from playwright.sync_api import sync_playwright

CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
BASE = "http://127.0.0.1:8125/"
out = {}

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)
    for lang in ["ko", "en", "ja", "vi", "zh"]:
        for w, h in [(1440, 900), (390, 844)]:
            ctx = b.new_context(viewport={"width": w, "height": h})
            page = ctx.new_page()
            errs = []
            page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)))
            page.goto(f"{BASE}?lang={lang}", wait_until="domcontentloaded", timeout=60000)
            page.wait_for_timeout(1000)
            r = {
                "overflow": page.evaluate("document.documentElement.scrollWidth - window.innerWidth"),
                "count": page.inner_text("#mktCount"),
                "errors": [e for e in errs if "CORS" not in e and "ERR_FAILED" not in e][:4],
            }
            if lang == "ko":
                s = {}
                for q in ["여행 가이드", "여행가이드", "여행도움", "친구대화", "친구", "이순신", "가족 기억", "David"]:
                    page.fill("#mktSearch", "")
                    page.fill("#mktSearch", q)
                    page.wait_for_timeout(320)
                    s[q] = page.inner_text("#mktCount")
                r["search"] = s
                page.fill("#mktSearch", "")
                page.wait_for_timeout(250)
                t = {}
                for cat in ["daily", "culture", "travel", "globalmate", "history", "memory", "pro", "all"]:
                    page.click(f'.cat-tab[data-cat="{cat}"]')
                    page.wait_for_timeout(160)
                    t[cat] = page.inner_text("#mktCount")
                r["tabs"] = t
                d = {}
                for key in ["kbeauty", "kdrama", "travel", "friend", "david", "yisunsin", "sejong"]:
                    page.click('.cat-tab[data-cat="all"]')
                    page.wait_for_timeout(100)
                    page.click(f'[data-demo="{key}"]')
                    page.wait_for_timeout(200)
                    d[key] = page.eval_on_selector_all("#demoChat .dc", "e => e.length")
                    page.click("#demoClose")
                    page.wait_for_timeout(100)
                r["demo_msgs"] = d
            out[f"{lang}-{w}"] = r
            ctx.close()
    b.close()

bad = [k for k, v in out.items() if v["overflow"] or v["errors"]]
print(json.dumps(out, ensure_ascii=False, indent=1))
print("FAIL" if bad else "PASS", bad)
