import sys, os
from playwright.sync_api import sync_playwright
CHROME="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
os.makedirs("screenshots", exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME)
    for name,w,h in (("base-desktop",1440,900),("base-mobile",390,844)):
        ctx=b.new_context(viewport={"width":w,"height":h},device_scale_factor=2 if w<500 else 1)
        pg=ctx.new_page()
        pg.goto("https://pro.aidodo.kr/",wait_until="networkidle",timeout=30000)
        pg.wait_for_timeout(600)
        pg.screenshot(path=f"screenshots/{name}.png")
        ctx.close()
    b.close()
print("ok")
