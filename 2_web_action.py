"""mock_sub.html 에서 멤버십 해지 직전 화면까지만 이동한다.

'멤버십 해지 확정' 버튼은 보이는지만 확인하고 절대 누르지 않는다.

실행:
    python 2_web_action.py            # 창 없이 실행
    python 2_web_action.py --show   # 창을 띄우고, Enter 를 누르면 닫힘

종료 코드: 0 = 확정 버튼 앞에서 정상적으로 멈춤, 1 = 중간에 실패
"""
import argparse
import re
import sys
from pathlib import Path

from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

HTML = Path(__file__).resolve().parent / "mock_sub.html"
TIMEOUT_MS = 5000

FIRST_HEADING = "내 계정"
# (버튼 이름 후보들, 누른 뒤 떠야 하는 제목)
STEPS = [
    (["계정 메뉴", "내 계정 메뉴", "계정 설정"], "계정 메뉴"),
    (["멤버십 관리", "멤버십 설정", "구독 관리"], "멤버십 관리"),
]
# 보이면 멈출 버튼. 누르지 않는다.
STOP_NAMES = ["멤버십 해지 확정"]


class StepError(Exception):
    """예상과 다른 화면이라 더 진행하면 안 되는 경우."""


def find_one_button(page, names):
    """후보 이름과 정확히 일치하는, 보이는 버튼이 하나일 때만 돌려준다."""
    pattern = re.compile("^(?:" + "|".join(re.escape(n) for n in names) + ")$")
    buttons = page.get_by_role("button", name=pattern)
    try:
        buttons.first.wait_for(state="visible")
    except PlaywrightError as e:
        raise StepError(f"버튼을 찾지 못함: 후보 {names}") from e
    count = buttons.count()
    if count != 1:
        raise StepError(f"버튼이 정확히 하나가 아님({count}개): 후보 {names}")
    return buttons


def check_heading(page, title):
    try:
        page.get_by_role("heading", name=title, exact=True).wait_for(state="visible")
    except PlaywrightError as e:
        raise StepError(f"제목 '{title}' 을(를) 확인하지 못함") from e
    print(f"[확인] 제목: {title}")


def click_step(page, names, next_title):
    blocked = set(names) & set(STOP_NAMES)
    if blocked:
        raise StepError(f"누르면 안 되는 버튼이 후보에 있음: {sorted(blocked)}")
    button = find_one_button(page, names)
    print(f"[클릭] {button.inner_text()}")
    button.click()
    check_heading(page, next_title)


def print_accessibility_tree(page):
    print("\n--- 현재 화면의 접근성 트리 ---", file=sys.stderr)
    try:
        print(page.locator("body").aria_snapshot(), file=sys.stderr)
    except Exception as e:  # 출력 실패가 원래 오류를 가리지 않게 한다
        print(f"(접근성 트리를 가져오지 못함: {e})", file=sys.stderr)


def run(page):
    page.goto(HTML.as_uri())
    check_heading(page, FIRST_HEADING)
    for names, next_title in STEPS:
        click_step(page, names, next_title)
    find_one_button(page, STOP_NAMES)
    print(f"[멈춤] '{STOP_NAMES[0]}' 버튼이 보입니다. 누르지 않고 멈춥니다.")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--show", action="store_true", help="브라우저 창을 띄운다")
    args = parser.parse_args()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not args.show)
        try:
            page = browser.new_page()
            page.set_default_timeout(TIMEOUT_MS)
            try:
                run(page)
                code = 0
            except (StepError, PlaywrightError) as e:
                print(f"[실패] {e}", file=sys.stderr)
                print_accessibility_tree(page)
                code = 1
            if args.show:
                input("Enter 를 누르면 브라우저를 닫습니다. ")
            return code
        finally:
            browser.close()


if __name__ == "__main__":
    sys.exit(main())
