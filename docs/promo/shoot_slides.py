from playwright.sync_api import sync_playwright
import os
base = os.path.dirname(os.path.abspath(__file__))
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1920, "height": 1080})
    pg.goto("file://" + os.path.join(base, "slides.html"))
    pg.wait_for_timeout(400)
    for sid in ["s1","s2","s3","s4","s5","s6","s7"]:
        pg.locator("#"+sid).screenshot(path=os.path.join(base, f"slide-{sid}.png"))
        print("shot", sid)
    b.close()
