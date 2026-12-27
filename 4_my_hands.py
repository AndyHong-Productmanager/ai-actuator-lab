import json, secrets
from pathlib import Path
from urllib.parse import urlparse
from mcp.server import MCPServer
from playwright.async_api import async_playwright

mcp = MCPServer("my-hands")
HOME = "http://localhost:8000/login.html"
ALLOWED_HOST = "localhost"                          # 비밀번호를 넣어도 되는 주소
SAFE_BUTTONS = {"로그인", "계정 메뉴", "멤버십 관리"}   # 그냥 눌러도 되는 버튼
VAULT = {"localhost": "demo-1234"}                  # 연습용 가짜 비밀번호
PENDING = Path(__file__).with_name("pending.json")
state = {}

async def page():
    if "page" not in state:
        state["pw"] = await async_playwright().start()
        browser = await state["pw"].chromium.launch(headless=False)
        state["page"] = await browser.new_page()
        await state["page"].goto(HOME)
    return state["page"]

@mcp.tool()
async def open_page(url: str) -> str:
    """연습용 페이지를 연다."""
    await (await page()).goto(url)
    return "열었습니다: " + url

@mcp.tool()
async def read_page() -> str:
    """지금 페이지의 접근성 트리를 읽는다."""
    tree = await (await page()).locator("body").aria_snapshot()
    for secret in VAULT.values():                   # 채운 비밀번호가 새지 않게 가린다
        tree = tree.replace(secret, "****")
    return tree

@mcp.tool()
async def click_button(name: str) -> str:
    """이름으로 버튼을 누른다."""
    if name not in SAFE_BUTTONS:
        return f"C2 차단: '{name}' 버튼은 허용 목록에 없습니다."
    await (await page()).get_by_role("button", name=name, exact=True).click()
    return f"'{name}' 눌렀습니다."

@mcp.tool()
async def fill_password() -> str:
    """저장된 비밀번호를 채운다. 값은 모델에게 돌려주지 않는다."""
    p = await page()
    host = urlparse(p.url).hostname                 # 모델의 말이 아니라 실제 주소
    if host != ALLOWED_HOST:
        return f"C2 차단: {host} 는 허용된 주소가 아닙니다."
    await p.get_by_label("비밀번호").fill(VAULT[host])
    return "비밀번호를 채웠습니다."

@mcp.tool()
async def request_cancel() -> str:
    """멤버십 해지를 사람에게 승인 요청한다."""
    rid = secrets.token_hex(3)
    PENDING.write_text(json.dumps({"id": rid, "action": "멤버십 해지 확정", "ok": False}), encoding="utf-8")
    return f"승인 대기 중입니다. 요청 번호 {rid}"

@mcp.tool()
async def finish_cancel(request_id: str) -> str:
    """사람이 승인한 해지 요청만 실행한다."""
    req = json.loads(PENDING.read_text(encoding="utf-8")) if PENDING.exists() else {}
    if req.get("id") != request_id or req.get("ok") is not True:
        return "C2 차단: 아직 사람이 승인하지 않았습니다."
    PENDING.unlink()                                # 승인은 한 번만 쓴다
    await (await page()).get_by_role("button", name=req["action"], exact=True).click()
    return "해지를 완료했습니다."

if __name__ == "__main__":
    mcp.run()
