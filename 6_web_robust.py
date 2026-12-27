"""실습 1 보완: 이름이 바뀌어도 후보로 찾고, 누를 때마다 화면을 확인하고, 모르면 읽어서 보고한다."""
import re, sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect, TimeoutError, Error

URL = Path(sys.argv[1] if len(sys.argv) > 1 else "mock_sub.html").resolve().as_uri()

# (누를 버튼 이름 후보, 눌린 뒤 보여야 할 제목)
STEPS = [
    ("계정 메뉴",             "계정 메뉴"),
    ("멤버십 관리|구독 관리", "멤버십 관리"),
]

def step(page, names, goal):
    button = page.get_by_role("button", name=re.compile(f"^({names})$"))
    try:
        button.click(timeout=3000)                                   # 한 개만 맞아야 누른다
        expect(page.get_by_role("heading", name=goal)).to_be_visible(timeout=3000)   # 결과 확인
    except (TimeoutError, Error, AssertionError):
        print(f"멈춤: '{names}' 단계 실패. 지금 화면:")
        print(page.locator("body").aria_snapshot())                  # 모델이 읽고 고칠 재료
        sys.exit(1)
    print(f"확인: '{goal}' 화면")

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    page.goto(URL)
    for names, goal in STEPS:
        step(page, names, goal)
    print("해지 확정 버튼 앞에서 멈췄습니다.")
    browser.close()
