import http.server, socketserver, threading, os
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PORT = 8815
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=ROOT, **k)
    def log_message(self, *a): pass
socketserver.ThreadingTCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Q); srv.daemon_threads = True
threading.Thread(target=srv.serve_forever, daemon=True).start()
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell")
    pg = b.new_context(viewport={"width":1440,"height":900}, locale="ko-KR").new_page()
    errs=[]; pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
    pg.goto(f"http://127.0.0.1:{PORT}/#packages", wait_until="domcontentloaded"); pg.wait_for_timeout(800)
    pg.click('a[data-product="p80"]'); pg.wait_for_timeout(700)
    print('after p80:', pg.evaluate("""() => ({view:(document.querySelector('.view[data-view]:not([hidden])')||{}).id, kind:(document.querySelector('#applyForm input[name=apKind]:checked')||{}).value, prod:(document.querySelector('#applyForm input[name=apProduct]:checked')||{}).value, pkgShown:!document.querySelector('[data-ap-for=package]').hidden, hash:location.hash, active:(document.querySelector('.side-nav [aria-current=page] .sl-t')||{}).textContent})"""))
    pg.goto(f"http://127.0.0.1:{PORT}/?r=1#apply", wait_until="domcontentloaded"); pg.wait_for_timeout(600)
    pg.click('#apSubmit'); pg.wait_for_timeout(200)
    pg.fill('#apCompany','테스트'); pg.fill('#apName','홍길동'); pg.fill('#apEmail','a@b.co'); pg.fill('#twinName','테스트 카드'); pg.fill('#twinKnow','노하우 한 줄'); pg.fill('#twinPrice','49,000원'); pg.check('#twinAgree')
    pg.click('#apSubmit'); pg.wait_for_timeout(2500)
    print('submit expert (local CORS) err:', pg.inner_text('#apErr')[:120], '| result hidden:', pg.evaluate("document.getElementById('apResult').hidden"))
    print('errors:', errs)
    b.close()
