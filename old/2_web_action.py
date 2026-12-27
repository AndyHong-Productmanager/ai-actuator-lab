import sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = Path("mock_sub.html").resolve().as_uri()
SHOW = "--show" in sys.argv          # 붙이면 창을 띄우고 천천히

with sync_playwright() as p:
    browser = p.chromium.launch(headless=not SHOW, slow_mo=800 if SHOW else 0)
    page = browser.new_page()
    page.goto(URL)
    start = time.perf_counter()
    page.get_by_role("button", name="계정 메뉴").click()
    page.get_by_role("button", name="멤버십 관리").click()
    page.get_by_role("button", name="멤버십 해지 확정").wait_for()
    print(f"해지 확정 버튼 앞에서 멈췄습니다. ({time.perf_counter() - start:.2f}초)")
    if SHOW:
        page.wait_for_timeout(3000)
    browser.close()
