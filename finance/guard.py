"""문지기. permissions.json 을 보고 켬·승인·끔을 가르고, 한도를 세고, 기록을 남긴다. 어느 MCP 에나 붙여 쓴다."""
import functools, json, secrets, sqlite3
from datetime import datetime
from pathlib import Path
from mcp.server.mcpserver.exceptions import ToolError

HERE = Path(__file__).resolve().parent
RULES, PENDING, LOG = HERE / "permissions.json", HERE / "pending.json", HERE / "log.jsonl"
WORK = {}

def rule(name):                                    # 부를 때마다 다시 읽는다. 끄면 바로 막힌다
    return json.loads(RULES.read_text(encoding="utf-8")).get(name, {"mode": "끔"})     # 안 적힌 일은 끔

def log(name, args, result):
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"때": f"{datetime.now():%Y-%m-%d %H:%M:%S}", "일": name, "값": args, "결과": result}, ensure_ascii=False, default=str) + "\n")

def used_today(name):
    if not LOG.exists(): return 0
    rows = [json.loads(l) for l in LOG.read_text(encoding="utf-8").splitlines()]
    return sum(size(r["값"]) for r in rows if r["일"] == name and r["결과"] == "시작" and r["때"].startswith(f"{datetime.now():%Y-%m-%d}"))

def size(args):                                    # 번호가 여러 개면 개수만큼 센다
    return max([len(v) for v in args.values() if isinstance(v, list)] or [1])

def check(name, args, approved=False):
    r, no = rule(name), None
    if r["mode"] not in ("켬", "승인"): no = f"'{name}' 은 꺼져 있습니다."
    elif size(args) > r.get("한 번에 최대", 10**9): no = f"한 번에 {r['한 번에 최대']}건까지만 됩니다."
    elif used_today(name) + size(args) > r.get("하루 최대", 10**9): no = f"하루 {r['하루 최대']}건을 넘습니다."
    elif "금액 최대" in r:                          # 금액이 어느 칸인지 권한표에 적는다. 못 찾으면 막는다
        money = args.get(r.get("금액 칸"))
        if not isinstance(money, (int, float)): no = "금액 칸을 찾지 못했습니다. 권한표의 '금액 칸'을 확인하세요."
        elif money > r["금액 최대"]: no = f"한 번에 {r['금액 최대']:,}원까지만 됩니다."
    if no: log(name, args, "거절"); raise ToolError(no + " 설정은 사람만 바꿀 수 있습니다.")
    return r["mode"] == "켬" or approved

def guarded(mcp):
    def wrap(fn):
        name = fn.__name__; WORK[name] = fn
        if rule(name)["mode"] == "끔": return fn    # 꺼진 일은 도구 목록에도 올리지 않는다
        @functools.wraps(fn)
        def run(**args):
            if check(name, args): return do(name, args)
            rid = secrets.token_hex(3)
            PENDING.write_text(json.dumps({"id": rid, "name": name, "args": args, "action": f"{rule(name)['설명']} {args}", "ok": False}, ensure_ascii=False, default=str), encoding="utf-8")
            log(name, args, "승인 요청"); return f"승인 대기 중입니다. 요청 번호 {rid}"
        return mcp.tool()(run)
    return wrap

def do(name, args):
    log(name, args, "시작")                        # 중간에 실패해도 한도에서 빠지지 않게 먼저 센다
    try: out = WORK[name](**args)
    except Exception as e: log(name, args, f"실패: {e}"); raise ToolError(str(e) if isinstance(e, ValueError) else "실행하다 실패했습니다. log.jsonl 을 확인하세요.")
    log(name, args, "했음"); return out

def finish(request_id: str) -> str:
    """사람이 승인한 요청만 실행한다."""
    req = json.loads(PENDING.read_text(encoding="utf-8")) if PENDING.exists() else {}
    if req.get("id") != request_id or req.get("ok") is not True:
        log("finish", {"id": request_id}, "거절"); return "차단: 아직 사람이 승인하지 않았습니다."
    PENDING.unlink(); check(req["name"], req["args"], approved=True)       # 그사이 껐다면 여기서 막힌다
    return str(do(req["name"], req["args"]))

def read_only(db):                                 # 읽기만 되고, 적어 둔 칸만 보이는 DB 연결
    con = sqlite3.connect(f"{Path(db).as_uri()}?mode=ro", uri=True); con.row_factory = sqlite3.Row
    ok = rule("읽어도 되는 칸")
    def gate(action, table, column, *_):
        if action == sqlite3.SQLITE_SELECT: return sqlite3.SQLITE_OK
        if action == sqlite3.SQLITE_READ and column in ok.get(table, []): return sqlite3.SQLITE_OK
        return sqlite3.SQLITE_DENY
    con.set_authorizer(gate); return con
