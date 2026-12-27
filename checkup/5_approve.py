import json
from datetime import datetime
from pathlib import Path

PENDING = Path(__file__).with_name("pending.json")
if not PENDING.exists():
    raise SystemExit("승인할 요청이 없습니다.")
req = json.loads(PENDING.read_text(encoding="utf-8"))
print(f"요청 {req['id']}: {req['action']}")
def log(result):                                   # 사람이 한 일도 기록에 남긴다
    with PENDING.with_name("log.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"때": f"{datetime.now():%Y-%m-%d %H:%M:%S}", "일": "사람", "값": req["action"], "결과": result}, ensure_ascii=False) + "\n")

if input("승인할까요? (y/n) ").strip().lower() == "y":
    req["ok"] = True
    PENDING.write_text(json.dumps(req), encoding="utf-8")
    log("승인"); print("승인했습니다.")
else:
    PENDING.unlink()
    log("승인 안 함"); print("거절했습니다.")
