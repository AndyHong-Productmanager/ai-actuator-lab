import sys, time
import pyautogui
from PIL import ImageGrab

pyautogui.FAILSAFE = True            # 마우스를 화면 모서리로 밀면 멈춘다

def shot(path="screen.png"):
    img = ImageGrab.grab()
    img.resize(pyautogui.size()).save(path)   # 사진 좌표와 마우스 좌표를 맞춘다

cmd = sys.argv[1]
if cmd == "shot":
    shot()
    print("screen.png 저장")
elif cmd == "click":
    x, y = int(sys.argv[2]), int(sys.argv[3])
    pyautogui.click(x, y)
    time.sleep(1)
    shot()
    print(f"({x}, {y}) 클릭 후 screen.png 다시 저장")
elif cmd == "speed":
    pyautogui.PAUSE = 0              # 명령마다 쉬는 기본 0.1초를 끈다
    t = time.perf_counter(); shot("speed.png"); a = time.perf_counter() - t
    t = time.perf_counter(); pyautogui.scroll(-3); b = time.perf_counter() - t
    print(f"[화면 찍고 저장]  {a * 1000:.0f} ms")
    print(f"[바로 스크롤]     {b * 1000:.1f} ms")
