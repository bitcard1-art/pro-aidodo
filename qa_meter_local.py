import os, sys, json, time, threading, functools, http.server, socketserver
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/ext/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

ROOT = '/workspace/work/pro-aidodo'
PORT = 8898
ORIGIN = f'http://127.0.0.1:{PORT}'
API = 'http://127.0.0.1:8799'

class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
Q.allow_reuse_address = True
socketserver.TCPServer.allow_reuse_address = True
httpd = socketserver.TCPServer(('127.0.0.1', PORT), Q)
threading.Thread(target=httpd.serve_forever, daemon=True).start()

out = {}

def run(browser, w, h, tag):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ko-KR', service_workers='block')
    pg = ctx.new_page()
    pg.add_init_script(f"window.AIDODO_PRO_API = '{API}';")
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:180]) if m.type == 'error' and 'api.aidodo.kr' not in m.text and 'cloud.aidodo' not in m.text else None)
    pg.goto(ORIGIN + '/?lang=ko#amMeter', wait_until='load')
    pg.wait_for_selector('#view-amMeter:not([hidden])', timeout=15000)
    pg.wait_for_selector('#ammCards .amm-card', timeout=15000)
    pg.wait_for_function("() => document.querySelectorAll('#ammCards .amm-card').length === 10", timeout=15000)
    pg.wait_for_function("() => (document.getElementById('ammBalance')||{}).textContent && document.getElementById('ammBalance').textContent.includes('P')", timeout=15000)
    out[f'cards_{tag}'] = pg.eval_on_selector_all('#ammCards .amm-card', 'els => els.length')
    out[f'balance0_{tag}'] = pg.inner_text('#ammBalance')
    out[f'overflow_view_{tag}'] = pg.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
    pg.screenshot(path=f'/workspace/work/pro-aidodo/screenshots/meter_local_{tag}_view.png', full_page=False)

    # 시작
    pg.click('#ammCards [data-amm-start]')
    pg.wait_for_selector('#meterSheet:not([hidden])', timeout=15000)
    pg.wait_for_timeout(1200)
    c1 = pg.inner_text('#meterClock')
    pg.wait_for_timeout(2300)
    c2 = pg.inner_text('#meterClock')
    out[f'clock1_{tag}'] = c1
    out[f'clock2_{tag}'] = c2
    out[f'live_note_{tag}'] = pg.inner_text('#meterRateNote')
    out[f'overflow_sheet_{tag}'] = pg.evaluate("() => { const b=document.querySelector('#meterSheet .meter-box'); return b ? b.scrollWidth - b.clientWidth : -1; }")
    pg.screenshot(path=f'/workspace/work/pro-aidodo/screenshots/meter_local_{tag}_chat.png', full_page=False)

    # 메시지 보내기
    pg.fill('#meterInput', '나트랑 아침에 가기 좋은 카페 있어?')
    pg.click('#meterSend')
    pg.wait_for_function("() => document.querySelectorAll('#meterMsgs .consult-msg').length >= 3", timeout=20000)
    out[f'msgs_{tag}'] = pg.eval_on_selector_all('#meterMsgs .consult-msg', 'els => els.map(e => e.innerText.slice(0,80))')
    pg.wait_for_timeout(1100)

    # 종료 · 정산
    pg.click('#meterEnd')
    pg.wait_for_selector('#meterReceipt:not([hidden])', timeout=15000)
    out[f'clock_final_{tag}'] = pg.inner_text('#meterClock')
    out[f'receipt_{tag}'] = pg.inner_text('#meterReceipt').replace('\n', ' | ')
    out[f'balance1_{tag}'] = pg.inner_text('#ammBalance')
    pg.screenshot(path=f'/workspace/work/pro-aidodo/screenshots/meter_local_{tag}_receipt.png', full_page=False)

    pg.click('#meterReceiptClose')
    pg.wait_for_selector('#meterSheet[hidden]', state='attached', timeout=8000)
    out[f'balance2_{tag}'] = pg.inner_text('#ammBalance')
    out[f'ledger_{tag}'] = pg.eval_on_selector_all('#ammLedger li', 'els => els.map(e => e.innerText.replace(/\\n/g," "))')

    # 적립
    pg.click('#ammGrant')
    pg.wait_for_timeout(800)
    out[f'balance3_{tag}'] = pg.inner_text('#ammBalance')
    out[f'grant_status_{tag}'] = pg.inner_text('#ammStatus')
    out[f'ledger_after_grant_{tag}'] = pg.eval_on_selector_all('#ammLedger li', 'els => els.map(e => e.innerText.replace(/\\n/g," "))')
    out[f'errs_{tag}'] = errs
    ctx.close()

with sync_playwright() as p:
    browser = p.chromium.launch()
    run(browser, 390, 844, '390')
    run(browser, 1440, 900, '1440')
    browser.close()

print(json.dumps(out, ensure_ascii=False, indent=2))
