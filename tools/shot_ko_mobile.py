import os
from playwright.sync_api import sync_playwright
CHROME="/workspace/tools/chrome-headless-shell-linux64/chrome-headless-shell"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME)
    c=b.new_context(viewport={"width":390,"height":844},device_scale_factor=2,is_mobile=True,has_touch=True)
    pg=c.new_page()
    pg.goto("https://pro.aidodo.kr/?lang=ko",wait_until="networkidle",timeout=40000)
    pg.wait_for_timeout(600)
    pg.screenshot(path="screenshots/live-side-13-mobile-header-ko-390.png")
    pg.click("#sideToggle"); pg.wait_for_timeout(600)
    pg.screenshot(path="screenshots/live-side-14-mobile-drawer-ko-390.png")
    c.close(); b.close()
print("ok")
