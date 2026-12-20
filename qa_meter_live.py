# ⏱️ pro.aidodo.kr 라이브 수용 테스트 — 아마추어 대화 초당 0.1원 과금 (테스트 포인트 · x402_test_points)
#   390×844 모바일 / 1440×900 데스크톱에서 실제로 눌러 확인한다.
import os, sys, json, re
os.environ.setdefault('LD_LIBRARY_PATH', '/workspace/.libs/ext/usr/lib/x86_64-linux-gnu')
from playwright.sync_api import sync_playwright

BASE = 'https://pro.aidodo.kr'
OUT = '/workspace/downloads'
os.makedirs(OUT, exist_ok=True)
out = {}

def run(browser, w, h, tag):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='ko-KR', service_workers='block')
    pg = ctx.new_page()
    errs = []
    api_payloads = {}
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.on('console', lambda m: errs.append('console: ' + m.text[:180]) if m.type == 'error' else None)

    def on_resp(resp):
        u = resp.url
        if '/v1/pro/amateur-meter/' in u and resp.request.method in ('POST', 'GET'):
            try:
                if '/sessions' in u and (u.endswith('/end') or re.search(r'/sessions$', u)):
                    api_payloads[resp.request.method + ' ' + u.split('/v1/pro/amateur-meter')[1]] = resp.json()
            except Exception:
                pass
    pg.on('response', on_resp)

    # ── 진입: 첫 화면 히어로 버튼으로 이동 ─────────────────────────────
    pg.goto(BASE + '/?lang=ko', wait_until='load')
    pg.wait_for_selector('#view-market:not([hidden])', timeout=20000)
    hero_btn = pg.locator('#view-market a[href="#amMeter"]').first
    out[f'hero_entry_visible_{tag}'] = hero_btn.is_visible()
    hero_btn.click()
    pg.wait_for_selector('#view-amMeter:not([hidden])', timeout=15000)
    pg.wait_for_selector('#ammCards .amm-card', timeout=20000)
    pg.wait_for_function("() => document.querySelectorAll('#ammCards .amm-card').length === 10", timeout=20000)
    pg.wait_for_function("() => { const b=document.getElementById('ammBalance'); return b && /P$/.test(b.textContent.trim()) && b.textContent.trim() !== '—'; }", timeout=20000)
    out[f'hash_{tag}'] = pg.evaluate('location.hash')
    out[f'cards_{tag}'] = pg.eval_on_selector_all('#ammCards .amm-card', 'els => els.length')
    out[f'balance0_{tag}'] = pg.inner_text('#ammBalance').strip()
    out[f'wallet_id_{tag}'] = pg.inner_text('#ammWalletId').strip()
    out[f'view_disclaimer_{tag}'] = pg.inner_text('.amm-warn').strip()
    out[f'view_overflow_{tag}'] = pg.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    out[f'view_title_{tag}'] = pg.title()
    pg.screenshot(path=f'{OUT}/pro-meter-live-{tag}-view.png')

    # ── 테스트 1: 대화 시작 → 초당 0.1원 실시간 카운터 ─────────────────
    pg.click('#ammCards [data-amm-start]')
    pg.wait_for_selector('#meterSheet:not([hidden])', timeout=20000)
    pg.wait_for_timeout(1050)
    c1 = pg.inner_text('#meterClock').strip()
    pg.wait_for_timeout(3050)
    c2 = pg.inner_text('#meterClock').strip()
    out[f'clock_t1_{tag}'] = c1
    out[f'clock_t2_{tag}'] = c2

    def parse_clock(s):
        m = re.match(r'^(\d+):(\d+)\s*·\s*([\d.]+)원$', s.strip())
        if not m: return None
        return int(m.group(1)) * 60 + int(m.group(2)), float(m.group(3))
    p1, p2 = parse_clock(c1), parse_clock(c2)
    out[f'counter_monotonic_{tag}'] = bool(p1 and p2 and p2[0] > p1[0] and p2[1] > p1[1])
    out[f'counter_matches_rate_{tag}'] = bool(p1 and p2 and abs(p1[1] - p1[0] / 10) < 0.001 and abs(p2[1] - p2[0] / 10) < 0.001)
    out[f'live_note_{tag}'] = pg.inner_text('#meterRateNote').strip()
    out[f'live_bal_{tag}'] = pg.inner_text('#meterLiveBal').strip()
    out[f'sheet_overflow_{tag}'] = pg.evaluate("() => { const b=document.querySelector('#meterSheet .meter-box'); return b ? b.scrollWidth - b.clientWidth : -1; }")
    pg.screenshot(path=f'{OUT}/pro-meter-live-{tag}-chat.png')

    # 대화 1턴 (실제 아마추어 답)
    pg.fill('#meterInput', '나트랑 아침에 가기 좋은 카페 있어?')
    pg.click('#meterSend')
    pg.wait_for_function("() => document.querySelectorAll('#meterMsgs .consult-msg').length >= 3", timeout=30000)
    out[f'messages_{tag}'] = pg.eval_on_selector_all('#meterMsgs .consult-msg', 'els => els.map(e => e.innerText.replace(/\\n+/g," | ").slice(0,140))')
    pg.wait_for_timeout(1600)

    # ── 테스트 2: 대화 종료 → 사용 시간 × 0.1원 정산 내역 ─────────────
    pg.click('#meterEnd')
    pg.wait_for_selector('#meterReceipt:not([hidden])', timeout=20000)
    final_clock = pg.inner_text('#meterClock').strip()
    receipt = pg.inner_text('#meterReceipt').replace('\n', ' | ')
    out[f'clock_final_{tag}'] = final_clock
    out[f'receipt_{tag}'] = receipt
    pf = parse_clock(final_clock)
    m_sec = re.search(r'사용 시간 \| \d+:\d+ \((\d+)초\)', receipt)
    m_amt = re.search(r'= ([\d.]+)원', receipt)
    out[f'receipt_math_{tag}'] = bool(pf and m_sec and m_amt and int(m_sec.group(1)) == pf[0] and abs(float(m_amt.group(1)) - pf[0] / 10) < 0.001)
    out[f'receipt_disclaimer_{tag}'] = ('실제 결제가 아닌 테스트 포인트입니다' in receipt)
    out[f'receipt_x402_{tag}'] = ('x402_test_points' in receipt and 'meteringMode: per_second' in receipt and 'realMoney: false' in receipt)

    # ── 테스트 3: 테스트 포인트 차감·적립 + 실돈 아님 문구 ─────────────
    bal_after_end = pg.inner_text('#ammBalance').strip()
    out[f'balance_after_end_{tag}'] = bal_after_end
    out[f'deducted_{tag}'] = bool(pf and abs(100.0 - float(bal_after_end.rstrip('P')) - pf[0] / 10) < 0.001)
    pg.screenshot(path=f'{OUT}/pro-meter-live-{tag}-receipt.png')

    pg.click('#meterReceiptClose')
    pg.wait_for_selector('#meterSheet[hidden]', state='attached', timeout=8000)
    out[f'ledger_after_end_{tag}'] = pg.eval_on_selector_all('#ammLedger li', 'els => els.map(e => e.innerText.replace(/\\n/g," "))')

    # 적립 버튼 +100.0P
    before_grant = float(pg.inner_text('#ammBalance').strip().rstrip('P'))
    pg.click('#ammGrant')
    pg.wait_for_function(f"() => parseFloat(document.getElementById('ammBalance').textContent) >= {before_grant + 99.9}", timeout=15000)
    out[f'balance_after_grant_{tag}'] = pg.inner_text('#ammBalance').strip()
    out[f'grant_status_{tag}'] = pg.inner_text('#ammStatus').strip()
    out[f'ledger_after_grant_{tag}'] = pg.eval_on_selector_all('#ammLedger li', 'els => els.map(e => e.innerText.replace(/\\n/g," "))')
    pg.wait_for_timeout(300)
    pg.screenshot(path=f'{OUT}/pro-meter-live-{tag}-wallet.png')

    # API payload 증거 (세션 생성·종료)
    for k, v in api_payloads.items():
        if k == 'POST /sessions':
            out[f'api_session_{tag}'] = {
                'status': v.get('session', {}).get('status'),
                'meteringMode': v.get('metering', {}).get('meteringMode'),
                'rateKrwPerSec': v.get('metering', {}).get('rateKrwPerSec'),
                'settlementRail': v.get('metering', {}).get('settlementRail'),
                'realMoney': v.get('metering', {}).get('realMoney'),
                'x402': v.get('x402'),
                'disclaimer': v.get('disclaimer'),
            }
        if 'sessions/' in k and k.endswith('/end'):
            s = v.get('settlement', {})
            out[f'api_settlement_{tag}'] = {
                'elapsedSeconds': s.get('elapsedSeconds'),
                'amountKrw': s.get('amountKrw'),
                'amountTenths': s.get('amountTenths'),
                'meteringMode': s.get('meteringMode'),
                'rateKrwPerSec': s.get('rateKrwPerSec'),
                'settlementRail': s.get('settlementRail'),
                'realMoney': s.get('realMoney'),
                'pointsBefore': s.get('pointsBefore'),
                'pointsCharged': s.get('pointsCharged'),
                'pointsAfter': s.get('pointsAfter'),
                'x402': s.get('x402'),
                'formula': s.get('formula'),
            }
    # 드로어 메뉴 진입 확인
    pg.click('#sideToggle')
    pg.wait_for_selector('#sideDrawer.is-open', timeout=8000)
    drawer_link = pg.locator('#sideDrawer a[data-nav="amMeter"]')
    out[f'drawer_link_visible_{tag}'] = drawer_link.is_visible()
    out[f'drawer_link_text_{tag}'] = drawer_link.inner_text().replace('\n', ' | ')
    drawer_link.click()
    pg.wait_for_timeout(400)
    out[f'drawer_after_hash_{tag}'] = pg.evaluate('location.hash')
    out[f'errs_{tag}'] = errs
    ctx.close()

def run_en(browser, w, h):
    ctx = browser.new_context(viewport={'width': w, 'height': h}, locale='en-US', service_workers='block')
    pg = ctx.new_page()
    errs = []
    pg.on('pageerror', lambda e: errs.append('pageerror: ' + str(e)[:200]))
    pg.goto(BASE + '/?lang=en#amMeter', wait_until='load')
    pg.wait_for_selector('#view-amMeter:not([hidden])', timeout=15000)
    pg.wait_for_selector('#ammCards .amm-card', timeout=20000)
    pg.wait_for_function("() => { const b=document.getElementById('ammBalance'); return b && /P$/.test(b.textContent.trim()) && b.textContent.trim() !== '—'; }", timeout=20000)
    out['en_title'] = pg.title()
    out['en_h1'] = pg.inner_text('#view-amMeter h1')
    out['en_disclaimer'] = pg.inner_text('.amm-warn')
    out['en_grant_btn'] = pg.inner_text('#ammGrant')
    out['en_card_btn'] = pg.inner_text('#ammCards [data-amm-start]')
    out['en_overflow_390'] = pg.evaluate('document.documentElement.scrollWidth - window.innerWidth')
    pg.screenshot(path=f'{OUT}/pro-meter-live-en-390-view.png')
    out['en_errs'] = errs
    ctx.close()

with sync_playwright() as p:
    browser = p.chromium.launch()
    run(browser, 390, 844, '390')
    run(browser, 1440, 900, '1440')
    run_en(browser, 390, 844)
    browser.close()

print(json.dumps(out, ensure_ascii=False, indent=2))
with open('/workspace/downloads/pro-meter-live-qa.json', 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
