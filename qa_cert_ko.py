import http.server, os, socketserver, threading, time
ROOT="/workspace/work/pro-aidodo"; OUT=os.path.join(ROOT,"screenshots")
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def log_message(self,*a): pass
socketserver.ThreadingTCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(("127.0.0.1",8813),Q); srv.daemon_threads=True
threading.Thread(target=srv.serve_forever,daemon=True).start(); time.sleep(0.3)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell")
    ctx=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True,locale="ko-KR")
    pg=ctx.new_page()
    pg.route("**/widget.js", lambda r: r.abort()); pg.route("**cs.aidodo.kr/**", lambda r: r.abort())
    pg.goto("http://127.0.0.1:8813/index.html?lang=ko#who", wait_until="domcontentloaded"); pg.wait_for_timeout(1500)
    pg.eval_on_selector(".who-cta","el=>el.scrollIntoView({block:'center'})"); pg.wait_for_timeout(500)
    pg.screenshot(path=os.path.join(OUT,"cert-who-cta-ko-390.png"))
    pg.goto("http://127.0.0.1:8813/index.html?lang=ko#preview", wait_until="domcontentloaded"); pg.wait_for_timeout(1200)
    pg.set_input_files("#twinCertFile", os.path.join(ROOT,"qa_cert_photo.jpg")); pg.wait_for_timeout(2500)
    pg.set_input_files("#twinCertFile", os.path.join(ROOT,"qa_cert_license.pdf")); pg.wait_for_timeout(1200)
    pg.eval_on_selector("#twinCertField","el=>el.scrollIntoView({block:'center'})"); pg.wait_for_timeout(600)
    pg.screenshot(path=os.path.join(OUT,"cert-preview-ko-390.png"))
    print(pg.evaluate("({doc:document.documentElement.scrollWidth,win:innerWidth,msg:document.getElementById('twinApplyMsg').innerText})"))
    ctx.close(); b.close()
for f in ("qa_cert_photo.jpg", "qa_cert_license.pdf"):
    try:
        os.remove(os.path.join(ROOT, f))
    except OSError:
        pass
