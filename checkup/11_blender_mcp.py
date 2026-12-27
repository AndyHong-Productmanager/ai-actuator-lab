"""클로드 쪽. 도구 호출을 블렌더로 전달만 한다."""
import json, socket
from mcp.server import MCPServer
from mcp.server.mcpserver import Image
from mcp.server.mcpserver.exceptions import ToolError   # 이걸로 알려야 실패 이유가 클로드에게 전달된다

mcp = MCPServer("my-blender")

def ask(cmd, **args):
    try:
        with socket.create_connection(("127.0.0.1", 9877), timeout=30) as s:
            s.sendall((json.dumps({"cmd": cmd, "args": args}) + "\n").encode())
            res = json.loads(s.makefile("r", encoding="utf-8").readline())
    except OSError:
        raise ToolError("블렌더에 닿지 않습니다. 블렌더를 켜고 blender_side.py 를 실행했는지 확인하세요.")
    if "error" in res: raise ToolError(res["error"])
    return res["ok"]

@mcp.tool()
def list_objects() -> list[dict]:
    """지금 장면에 있는 물체의 이름과 위치를 돌려준다."""
    return ask("list_objects")

@mcp.tool()
def add_row(count: int, gap: float, start: float = 0) -> str:
    """상자를 한 줄로 세운다. count 는 개수(한 번에 200개까지), gap 은 중심 사이 간격(미터), start 는 첫 상자의 위치."""
    return ask("add_row", count=count, gap=gap, start=start)

@mcp.tool()
def add_bars(labels: list[str], values: list[float]) -> str:
    """값의 크기만큼 높이가 다른 막대를 나란히 세운다. 3D 그래프를 만들 때 쓴다."""
    return ask("add_bars", labels=labels, values=values)

@mcp.tool()
def look() -> Image:
    """지금 블렌더 화면을 사진으로 돌려준다. 작업한 뒤 결과를 확인할 때 쓴다."""
    return Image(path=ask("look"))

if __name__ == "__main__":
    mcp.run()
