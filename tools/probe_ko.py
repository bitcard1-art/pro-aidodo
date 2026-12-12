import http.server, os, socketserver, threading, time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT=8819
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self,*a,**k): super().__init__(*a,directory=ROOT,**k)
    def log_message(self,*a): pass
socketserver.ThreadingTCPServer.allow_reuse_address=True
srv=socketserver.ThreadingTCPServer(("127.0.0.1",PORT),Q); srv.daemon_threads=True
threading.Thread(target=srv.serve_forever,daemon=True).start(); time.sleep(.3)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell")
    ctx=b.new_context(viewport={"width":1440,"height":900}, locale="ko-KR"); pg=ctx.new_page()
    reqs=[]
    pg.on("request", lambda r: reqs.append(r.url.split('/')[-1]) if '/assets/lang/' in r.url else None)
    pg.goto(f"http://127.0.0.1:{PORT}/", wait_until="networkidle"); pg.wait_for_timeout(400)
    print("ko-KR lang files:", reqs, "| lang:", pg.evaluate("document.documentElement.lang"))
    print("h1:", pg.inner_text('h1')[:40])
    b.close()
