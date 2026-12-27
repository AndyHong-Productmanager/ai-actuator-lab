import json
from pathlib import Path

PENDING = Path(__file__).with_name("pending.json")
if not PENDING.exists():
    raise SystemExit("승인할 요청이 없습니다.")
req = json.loads(PENDING.read_text(encoding="utf-8"))
print(f"요청 {req['id']}: {req['action']}")
if input("승인할까요? (y/n) ").strip().lower() == "y":
    req["ok"] = True
    PENDING.write_text(json.dumps(req), encoding="utf-8")
    print("승인했습니다.")
else:
    PENDING.unlink()
    print("거절했습니다.")
