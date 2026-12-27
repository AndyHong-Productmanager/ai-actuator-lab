"""연습용 가계부 앱에 붙이는 입구. guard.py 는 그대로 쓰고 권한표만 다르다. 돈은 모두 가짜다."""
from mcp.server import MCPServer
import guard

ACCOUNTS = {"생활비": 820000, "저축": 3000000}
SPENT = {"식비": 214000, "교통": 58000, "구독": 41700}
mcp = MCPServer("finance")
tool = guard.guarded(mcp)

@tool
def balance() -> dict:
    """통장별 잔액을 보여 준다."""
    return ACCOUNTS

@tool
def spending() -> dict:
    """이번 달 항목별 지출 합계를 보여 준다. 거래 상대와 메모는 주지 않는다."""
    return SPENT

@tool
def transfer(source: str, target: str, amount: int) -> str:
    """내 통장 사이에서 돈을 옮긴다. amount 는 원."""
    if source not in ACCOUNTS or target not in ACCOUNTS or not 0 < amount <= ACCOUNTS[source]: raise ValueError("통장 이름이나 금액이 맞지 않습니다")
    ACCOUNTS[source] -= amount; ACCOUNTS[target] += amount
    return f"{source}에서 {target}으로 {amount:,}원 옮겼습니다."

mcp.tool()(guard.finish)
if __name__ == "__main__": mcp.run()
