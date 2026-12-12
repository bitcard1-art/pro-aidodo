import http.server, os, socketserver, threading, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT=8817
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def log_message(self,*a): pass
socketserver.ThreadingTCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(("127.0.0.1",PORT),Q); srv.daemon_threads=True
threading.Thread(target=srv.serve_forever,daemon=True).start(); time.sleep(.3)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell")
    ctx=b.new_context(viewport={"width":1280,"height":900}); pg=ctx.new_page()
    logs=[]; reqs=[]
    pg.on("console", lambda m: logs.append(m.type+':'+m.text[:200]))
    pg.on("request", lambda r: reqs.append(r.url))
    pg.on("response", lambda r: reqs.append('RESP %s %s'%(r.status, r.url)))
    pg.goto(f"http://127.0.0.1:{PORT}/", wait_until="networkidle")
    print("head?", pg.evaluate("!!document.head"), "| hasDict fn?", pg.evaluate("typeof window.AIDODO_I18N"))
    pg.evaluate("window.AIDODO_SET_LANG('en')")
    pg.wait_for_timeout(1200)
    print("reqs:", [u.split('/')[-1] for u in reqs if 'lang' in u or 'RESP' in u][-6:])
    print("dict keys:", pg.evaluate("Object.keys((window.AIDODO_I18N||{}).en||{}).length"))
    print("h1:", pg.inner_text('h1')[:60])
    print("logs:", logs[:8])
    b.close()
