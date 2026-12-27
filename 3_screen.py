"""화면에서 버튼을 찾아 한 번만 누르는 도구.

설치:  pip install pyautogui pillow opencv-python

  python 3_screen.py shot                          화면을 찍어 screen.png 로 저장
  python 3_screen.py learn 왼쪽 위 오른쪽 아래     screen.png 에서 버튼만 잘라 button.png 로 저장
  python 3_screen.py press                         button.png 와 닮은 곳을 찾아 한 번 누름

급히 멈추려면 마우스를 화면 모서리 끝으로 옮기세요 (FAILSAFE).

press 종료 코드: 0 = 누른 뒤 버튼이 사라지거나 바뀜
                 1 = 누르지 않음, 또는 도중에 멈춤
                 2 = 눌렀지만 버튼이 그대로 있음
"""
import argparse
import sys
import time
from pathlib import Path

import cv2
import numpy as np
import pyautogui
from PIL import Image

pyautogui.FAILSAFE = True

HERE = Path(__file__).resolve().parent
SCREEN = HERE / "screen.png"
BUTTON = HERE / "button.png"

THRESHOLD = 0.80     # 이 값을 넘어야 같은 버튼으로 봄
WAIT_AFTER = 1.5     # 누른 뒤 다시 확인하기까지 기다리는 시간(초)


def take_screen():
    """화면을 찍고, 사진 1픽셀이 마우스 좌표 1칸이 되도록 크기를 맞춘다."""
    image = pyautogui.screenshot().convert("RGB")
    size = tuple(pyautogui.size())
    if image.size != size:
        image = image.resize(size, Image.Resampling.LANCZOS)
    return image


def find_all(screen, button):
    """button 과 닮은 곳을 [(왼쪽, 위, 닮은 정도), ...] 로 돌려준다."""
    big = np.array(screen)
    small = np.array(button)
    h, w = small.shape[:2]
    if h > big.shape[0] or w > big.shape[1]:
        return []

    scores = cv2.matchTemplate(big, small, cv2.TM_CCOEFF_NORMED)
    scores = np.nan_to_num(scores, nan=0.0, posinf=0.0, neginf=0.0)

    found = []
    while True:
        _, score, _, (x, y) = cv2.minMaxLoc(scores)
        if score <= THRESHOLD:
            return found
        # 위 점수는 전체 밝기나 색이 달라도 높게 나오므로 실제 색도 비교한다.
        patch = big[y:y + h, x:x + w].astype(np.int16)
        color = 1 - np.abs(patch - small).mean() / 255
        if color > THRESHOLD:
            found.append((x, y, score))
            # 같은 버튼이 몇 픽셀 옆에서 또 잡히지 않도록 주변을 지운다.
            dx, dy = max(1, w // 2), max(1, h // 2)
            scores[max(0, y - dy):y + dy + 1, max(0, x - dx):x + dx + 1] = -1
        else:
            scores[y, x] = -1


def shot():
    image = take_screen()
    image.save(SCREEN)
    print(f"저장했어요: {SCREEN} ({image.width}x{image.height})")
    return 0


def learn(left, top, right, bottom):
    if not SCREEN.exists():
        print("screen.png 가 없어요. 먼저 shot 을 실행하세요.")
        return 1
    with Image.open(SCREEN) as source:
        image = source.convert("RGB")
    if not (0 <= left < right <= image.width and 0 <= top < bottom <= image.height):
        print(f"좌표가 잘못됐어요. 사진 크기는 {image.width}x{image.height} 이고, "
              "순서는 왼쪽 위 오른쪽 아래예요.")
        return 1

    button = image.crop((left, top, right, bottom))
    if button.width < 8 or button.height < 8:
        print("너무 작아요. 가로세로 8픽셀 이상으로 잘라 주세요.")
        return 1
    if np.array(button).std(axis=(0, 1)).max() < 2:
        print("한 가지 색뿐이라 구별할 수 없어요. 글자나 테두리가 들어가게 잘라 주세요.")
        return 1

    button.save(BUTTON)
    print(f"저장했어요: {BUTTON} ({button.width}x{button.height})")
    return 0


def press():
    if not BUTTON.exists():
        print("button.png 가 없어요. 먼저 learn 을 실행하세요.")
        return 1
    with Image.open(BUTTON) as source:
        button = source.convert("RGB")
    w, h = button.size

    clicked = False
    try:
        found = find_all(take_screen(), button)
        if len(found) != 1:
            print(f"닮은 곳이 {len(found)}개라서 누르지 않았어요.")
            for x, y, score in found:
                print(f"  ({x}, {y}) 닮은 정도 {score:.1%}")
            return 1

        x, y, score = found[0]
        cx, cy = x + w // 2, y + h // 2
        pyautogui.click(cx, cy)
        clicked = True
        print(f"({cx}, {cy}) 을 한 번 눌렀어요. 닮은 정도 {score:.1%}")

        # 마우스가 올라가 있으면 버튼 색이 바뀔 수 있으니 옆으로 비킨 뒤 확인한다.
        pyautogui.moveTo(x - 30 if x >= 40 else x + w + 30, cy)
        time.sleep(WAIT_AFTER)
        after = find_all(take_screen(), button)
    except pyautogui.FailSafeException:
        state = "버튼은 이미 한 번 눌렀고, 결과는 확인하지 못했어요." if clicked \
            else "버튼은 누르지 않았어요."
        print(f"마우스가 화면 모서리에 있어서 멈췄어요. {state}")
        return 1

    if any(abs(ax - x) <= w // 2 and abs(ay - y) <= h // 2 for ax, ay, _ in after):
        print("버튼이 그 자리에 그대로 있어요. 다시 누르지 않고 멈춥니다. "
              "화면을 직접 확인해 주세요.")
        return 2
    print("버튼이 그 자리에서 사라졌거나 모양이 바뀌었어요.")
    return 0


def main():
    parser = argparse.ArgumentParser(description="화면에서 버튼을 찾아 한 번만 누르는 도구")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("shot", help="화면을 찍어 screen.png 로 저장")
    learn_parser = commands.add_parser("learn", help="버튼만 잘라 button.png 로 저장")
    for name in ("left", "top", "right", "bottom"):
        learn_parser.add_argument(name, type=int)
    commands.add_parser("press", help="버튼을 찾아 한 번 누름")
    args = parser.parse_args()

    if args.command == "shot":
        return shot()
    if args.command == "learn":
        return learn(args.left, args.top, args.right, args.bottom)
    return press()


if __name__ == "__main__":
    sys.exit(main())
