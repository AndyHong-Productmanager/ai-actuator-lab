# AI에게 손발 달아 보기

에이전트 시리즈 4부 실습편의 완성 코드입니다. 웹 구조를 읽는 손발, 화면을 보고 누르는 손발, 클로드 코드에 꽂는 MCP 도구를 만듭니다.

> 연습용입니다. 비밀번호 `demo-1234`는 가짜이고, 사이트도 내 컴퓨터에서만 열리는 가짜 페이지입니다. 진짜 비밀번호를 코드에 적지 마세요.

## 설치 (파이썬 3.11 이상)

맥·리눅스

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/playwright install chromium
```

윈도우는 `.venv/bin/` 대신 `.venv\Scripts\`를 씁니다. 코드는 리눅스에서 확인했습니다.

## 실습

| 파일 | 하는 일 |
|---|---|
| `1_compare_tree.py` | 웹 문서 전체와 접근성 트리의 글자 수 비교 |
| `2_web_action.py` | 버튼 이름으로 세 단계를 지나 해지 버튼 앞에서 멈춤 (`--show`를 붙이면 창이 보임) |
| `3_screen.py` | `shot` 화면 찍기, `click x y` 누르고 다시 찍기, `speed` 시간 재기 |
| `4_my_hands.py` | 허용 목록·주소 검사·사람 승인이 들어 있는 MCP 서버 |
| `5_approve.py` | 사람이 해지 요청을 승인하거나 거절 |

`3_screen.py`는 실제 마우스를 움직입니다. 맥은 "손쉬운 사용"과 "화면 기록" 권한이 필요하고, 마우스를 화면 모서리 끝까지 밀면 다음 명령에서 멈춥니다.

## 클로드 코드에 꽂기

터미널 하나에서 연습 사이트를 켜 둡니다.

```bash
.venv/bin/python -m http.server 8000 --bind 127.0.0.1
```

다른 터미널에서 등록하고 클로드 코드를 새로 켭니다.

```bash
claude mcp add my-hands -- "$PWD/.venv/bin/python" "$PWD/4_my_hands.py"
```

이렇게 시켜 보세요.

```
my-hands 도구만 써서 http://localhost:8000/login.html 에 로그인하고 멤버십을 해지해 줘.
```

승인은 사람이 직접 합니다: `.venv/bin/python 5_approve.py`

## 한계

막는 것은 `my-hands` 도구를 거친 요청뿐입니다. 터미널을 쓸 수 있는 에이전트는 `pending.json`을 직접 고치거나 다른 코드로 버튼을 누를 수 있습니다. 실제로 쓰려면 승인 기록을 에이전트가 손댈 수 없는 곳에 두어야 합니다.
