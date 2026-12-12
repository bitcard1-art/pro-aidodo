#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""5개국어 검증: 언어 전환 · 한국어 잔존 · 가로 오버플로 · 콘솔 에러 · 스크린샷."""
import http.server, io, json, os, re, socketserver, threading, time

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "screenshots")
os.makedirs(OUT, exist_ok=True)
PORT = 8802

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
BASE = f"http://127.0.0.1:{PORT}/"

from playwright.sync_api import sync_playwright
CHROME = "/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
HANGUL = re.compile(r"[\uac00-\ud7a3]")
report = {}

SCAN_JS = """
() => {
  const bad = [];
  const walk = (root) => {
    const it = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    let n;
    while ((n = it.nextNode())) {
      const p = n.parentNode;
      if (!p) continue;
      const tag = p.nodeName;
      if (tag === 'SCRIPT' || tag === 'STYLE' || tag === 'NOSCRIPT') continue;
      if (/[\\uac00-\\ud7a3]/.test(n.nodeValue)) {
        const t = n.nodeValue.replace(/\\s+/g, ' ').trim();
        if (t) bad.push(t.slice(0, 90));
      }
    }
    document.querySelectorAll('[placeholder],[aria-label],[title]').forEach(el => {
      ['placeholder','aria-label','title'].forEach(a => {
        const v = el.getAttribute(a);
        if (v && /[\\uac00-\\ud7a3]/.test(v)) bad.push(a + ': ' + v.slice(0,60));
      });
    });
  };
  walk(document.body);
  return { n: bad.length, sample: bad.slice(0, 12) };
}
"""

OVERFLOW_JS = """
() => {
  const de = document.documentElement;
  const wide = [];
  document.querySelectorAll('body *').forEach(el => {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && (r.right > de.clientWidth + 2 || r.left < -2)) {
      const cs = getComputedStyle(el);
      if (cs.position === 'fixed' || cs.overflowX === 'auto' || cs.overflowX === 'scroll') return;
      wide.push(el.tagName.toLowerCase() + '.' + (el.className || '').toString().split(' ')[0] + ' ' + Math.round(r.left) + '..' + Math.round(r.right));
    }
  });
  return { scrollW: de.scrollWidth, clientW: de.clientWidth, wide: wide.slice(0, 8) };
}
"""

with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME)

    # ---------- desktop: 각 언어 ----------
    ctx = b.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    errs, bad = [], []
    page.on("console", lambda m: errs.append(m.text[:200]) if m.type == "error" else None)
    page.on("pageerror", lambda e: errs.append("pageerror: " + str(e)[:200]))
    page.on("response", lambda r: bad.append((r.status, r.url[-60:])) if r.status >= 400 else None)

    langs = []
    page.on("request", lambda r: langs.append(r.url.split("/")[-1]) if "/assets/lang/" in r.url else None)
    page.goto(BASE, wait_until="networkidle", timeout=30000)
    report["ko_langfiles"] = list(langs)
    report["ko"] = {"title": page.title(), "scan": page.evaluate(SCAN_JS),
                    "ovf": page.evaluate(OVERFLOW_JS)}
    page.screenshot(path=os.path.join(OUT, "i18n-ko-desktop.png"))

    for lang in ("en", "ja", "vi", "zh"):
        page.click(f'.lang-switch [data-lang="{lang}"]')
        page.wait_for_timeout(400)
        info = page.evaluate("""() => ({lang: document.documentElement.lang, title: document.title,
            pressed: (document.querySelector('.lang-switch [aria-pressed="true"]')||{}).textContent,
            url: location.search, desc: (document.querySelector('meta[name=description]')||{}).content.slice(0,60)})""")
        info["scan"] = page.evaluate(SCAN_JS)
        info["ovf"] = page.evaluate(OVERFLOW_JS)
        report[lang] = info
        page.screenshot(path=os.path.join(OUT, f"i18n-{lang}-desktop-market.png"))

    # EN 머니 뷰 · JA 데모 · VI 미리보기
    page.goto(BASE + "?lang=en#money", wait_until="networkidle")
    page.wait_for_timeout(500)
    report["en_money"] = page.evaluate(SCAN_JS)
    report["en_money"]["ovf"] = page.evaluate(OVERFLOW_JS)
    page.screenshot(path=os.path.join(OUT, "i18n-en-desktop-money.png"), full_page=False)

    page.goto(BASE + "?lang=ja#market", wait_until="networkidle")
    page.wait_for_timeout(400)
    page.click('[data-demo="global"]')
    page.wait_for_timeout(400)
    report["ja_demo"] = page.evaluate(SCAN_JS)
    page.screenshot(path=os.path.join(OUT, "i18n-ja-demo-global.png"))
    page.click("#demoClose")

    page.goto(BASE + "?lang=vi#preview", wait_until="networkidle")
    page.wait_for_timeout(400)
    page.click('#twinBillChoice input[value="sec"]', force=True)
    page.fill("#twinPrice", "100.000d")
    page.fill("#twinKnow", "Tôi hướng dẫn ẩm thực địa phương Hàn Quốc cho khách Việt, chỉ trong 10 phút.")
    page.click("#twinForm button[type=submit]")
    page.wait_for_timeout(300)
    report["vi_preview"] = page.evaluate(SCAN_JS)
    page.screenshot(path=os.path.join(OUT, "i18n-vi-preview-sec.png"))

    page.goto(BASE + "?lang=zh#packages", wait_until="networkidle")
    page.wait_for_timeout(400)
    report["zh_packages"] = page.evaluate(SCAN_JS)
    report["zh_packages"]["ovf"] = page.evaluate(OVERFLOW_JS)
    page.screenshot(path=os.path.join(OUT, "i18n-zh-desktop-packages.png"))

    report["langfiles_after_switch"] = list(langs)
    report["desktop_console"] = errs[:10]
    report["desktop_400"] = bad[:10]
    ctx.close()

    # ---------- mobile 390 ----------
    for lang in ("ko", "en", "ja", "vi", "zh"):
        m = b.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2,
                          is_mobile=True, has_touch=True)
        mp = m.new_page()
        merr = []
        mp.on("console", lambda x: merr.append(x.text[:160]) if x.type == "error" else None)
        mp.on("pageerror", lambda e: merr.append("pageerror: " + str(e)[:160]))
        mp.goto(BASE + ("?lang=" + lang if lang != "ko" else ""), wait_until="networkidle")
        mp.wait_for_timeout(400)
        ovf = mp.evaluate(OVERFLOW_JS)
        hdr = mp.evaluate("""() => {
          const sel = document.querySelector('.lang-select');
          const pill = document.querySelector('.lang-switch');
          const btn = document.getElementById('menuBtn');
          const brand = document.querySelector('.brand-sub');
          const r = el => el ? Math.round(el.getBoundingClientRect().right) : null;
          return {selectRight: r(sel), pillsRight: r(pill), menuRight: r(btn), brandRight: r(brand),
                  selectVisible: sel ? getComputedStyle(sel).display !== 'none' : null,
                  pillsVisible: pill ? getComputedStyle(pill).display !== 'none' : null};
        }""")
        report[f"m_{lang}"] = {"ovf": ovf, "hdr": hdr, "console": merr[:5]}
        mp.screenshot(path=os.path.join(OUT, f"i18n-m-{lang}-390.png"))
        m.close()

    b.close()

io.open("tools/i18n/report.json","w",encoding="utf-8").write(json.dumps(report, ensure_ascii=False, indent=1))
for k, v in report.items():
    if isinstance(v, dict) and "scan" in v:
        print(k, "| hangul:", v["scan"]["n"], "| sample:", v["scan"]["sample"][:3])
    elif isinstance(v, dict):
        print(k, "| hangul:", v.get("n"), "| ovf:", (v.get("ovf") or {}).get("scrollW"), "/", (v.get("ovf") or {}).get("clientW"), "| console:", v.get("console"))
print("ko lang files:", report.get("ko_langfiles"), "| after switching:", report.get("langfiles_after_switch"))
print("desktop errors:", report["desktop_console"], report["desktop_400"])
