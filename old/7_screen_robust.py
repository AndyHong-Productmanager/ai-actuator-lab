"""실습 2 보완: 좌표를 외우지 않고 버튼 그림을 기억했다가, 누르기 직전에 새로 찍어 다시 찾는다."""
import sys, time
import pyautogui, pyscreeze
from PIL import Image, ImageGrab

pyautogui.FAILSAFE = True

def grab():
    return ImageGrab.grab().convert("RGB").resize(pyautogui.size())

def find(target, screen):
    """화면에서 버튼 그림을 전부 찾는다. 거의 같은 자리는 하나로 친다."""
    spots = []
    try:
        for b in pyautogui.locateAll(target, screen, confidence=0.95):
            if all(abs(b.left - s.left) + abs(b.top - s.top) > 10 for s in spots):
                spots.append(b)
    except (pyautogui.ImageNotFoundException, pyscreeze.ImageNotFoundException):
        pass
    return spots

cmd = sys.argv[1]
if cmd == "learn":                                   # learn x y w h : 버튼 그림을 저장
    x, y, w, h = map(int, sys.argv[2:6])
    grab().crop((x, y, x + w, y + h)).save("button.png")
    print("button.png 저장")
elif cmd == "press":
    target = Image.open("button.png")
    for n in range(3):                               # 화면이 늦게 뜰 수 있으니 세 번까지 다시 찍는다
        spots = find(target, grab())
        if len(spots) == 1:
            break
        time.sleep(1)
    else:
        sys.exit(f"멈춤: 버튼이 {len(spots)}개 보입니다. 누르지 않았습니다.")
    x, y = map(int, pyautogui.center(spots[0]))
    pyautogui.click(x, y)
    time.sleep(1)
    if find(target, grab()):                         # 안 바뀌었다고 또 누르지 않는다
        sys.exit(f"멈춤: ({x}, {y}) 를 눌렀지만 화면이 그대로입니다. 확인이 필요합니다.")
    print(f"({x}, {y}) 클릭, 화면이 바뀐 것을 확인했습니다.")
