"""내 검진 프로그램(checkup.py)에 붙이는 입구. 계산은 원래 프로그램이, 허락은 guard.py 가 한다."""
from datetime import date
from mcp.server import MCPServer
import checkup, guard                              # checkup.py 는 원래 있던 내 프로그램. 한 줄도 고치지 않는다

mcp = MCPServer("checkup")
tool = guard.guarded(mcp)
checkup.db().close()                               # 연습용 자료가 없으면 만든다

@tool
def list_checkups(day: date) -> list[dict]:
    """그날 검진 목록을 번호로 돌려준다. 이름과 연락처는 주지 않는다. day 는 2026-12-28 형식."""
    rows = guard.read_only(checkup.DB).execute("select id, 공복혈당, 수축기혈압, LDL, sent from checkup where day=? order by id", (str(day),))
    return [{"번호": r["id"], "기준 넘은 항목": checkup.over(r), "발송": bool(r["sent"])} for r in rows]

@tool
def make_letter(checkup_id: int) -> str:
    """검진 번호 하나의 결과지를 파일로 만든다. 내용은 돌려주지 않는다."""
    checkup.make_letter(checkup_id); return f"{checkup_id}번 결과지를 만들었습니다."

@tool
def send_letters(checkup_ids: list[int]) -> str:
    """결과지를 발송한다. 승인이 필요하면 요청 번호를 돌려준다."""
    for i in checkup_ids:
        if not (checkup.OUT / f"{i}.txt").exists(): raise ValueError(f"{i}번 결과지가 아직 없습니다")
    con = guard.read_only(checkup.DB)
    done = [r["id"] for r in con.execute("select id, sent from checkup") if r["sent"] and r["id"] in checkup_ids]
    if done: raise ValueError(f"{done} 은 이미 보냈습니다")
    for i in checkup_ids: checkup.send(i)
    return f"보냄 {checkup_ids}"

@tool
def edit_result(checkup_id: int, item: str, value: int) -> str:
    """검진 수치를 고친다."""
    raise ValueError("이 연습에서는 만들지 않았습니다")

mcp.tool()(guard.finish)
if __name__ == "__main__": mcp.run()
