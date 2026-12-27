"""Optional browser smoke test. Run after installing Playwright and Chromium."""
import threading
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
from run import server

OUT = Path(__file__).parent / "docs" / "ux"
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv("CHROME_BIN"))
    for w,h in [(1280,800),(390,844)]:
        with server(0) as http:
            threading.Thread(target=http.serve_forever,daemon=True).start()
            page=browser.new_page(viewport={"width":w,"height":h},device_scale_factor=1.25)
            page.set_default_timeout(4000)
            page.goto(f"http://127.0.0.1:{http.server_port}")
            def shot(name):
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
                page.screenshot(path=OUT/f"{name}-{w}.png")
            page.wait_for_selector('article')
            shot("feed")
            page.click("#new")
            page.fill('[name=title]',"Library wifi drops every hour")
            page.fill('[name=location]',"Library")
            page.locator('#suggest button').first.wait_for()
            assert page.locator('#suggest button').first.get_attribute("data-id")=="1"
            page.fill('[name=details]',"Connection drops near the windows on level two.")
            page.check("[name=masked]")
            shot("match")
            page.click("#suggest button:first-of-type")
            page.click('[data-op=vote]')
            page.wait_for_selector('article[data-id="1"] .active',state='attached')
            page.click("#back")
            page.click("#new")
            for key,val in [('title','Library link issue'),('location','Library'),('details','Signal loss')]:
                page.fill(f'[name={key}]',val)
            page.check("[name=masked]")
            page.click("#form .primary")
            page.wait_for_selector('article[data-id="25"]',state="attached")
            page.wait_for_function("document.querySelector('#side').innerText.includes('Anonymous')")
            page.select_option("#actor",label="Moderator")
            if w<800: page.click('article[data-id="25"] .link')
            page.wait_for_selector('[data-op=hide]')
            page.select_option("#actor",label="Administrator")
            if w<800: page.click('article[data-id="25"] .link')
            page.click('[data-op=advance]')
            page.wait_for_function("document.querySelector('#side').innerText.includes('Under Review')")
            page.wait_for_timeout(2350)
            page.evaluate("window.scrollTo(0,0)")
            shot("admin")
            print(browser.version,w,h,"PASS: feed, suggestions, vote, masked creation, staff controls, review, width")
            page.close()
            http.shutdown()
    browser.close()
