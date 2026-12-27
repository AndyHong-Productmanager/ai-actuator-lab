from pathlib import Path
from playwright.sync_api import sync_playwright

URL = Path("mock_sub.html").resolve().as_uri()

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL)
    dom = page.content()
    tree = page.locator("body").aria_snapshot()
    print(f"[전체 문서(DOM)]  {len(dom):,} 글자")
    print(f"[접근성 트리]     {len(tree):,} 글자")
    print(tree)
    browser.close()
