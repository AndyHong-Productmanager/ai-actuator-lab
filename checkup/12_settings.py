"""권한을 켜고 끄는 화면. 내가 직접 터미널에서 실행하고 브라우저로 연다."""
import html, json, secrets, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from guard import LOG, RULES

TOKEN = secrets.token_hex(16)                      # 다른 웹페이지가 몰래 누르지 못하게 한다
MODES = ["켬", "승인", "끔"]
CSS = "body{font-family:sans-serif;max-width:860px;margin:40px auto;background:#f5f6f8;color:#1c2230}.r{display:flex;align-items:center;gap:10px;background:#fff;border:1px solid #dde1e8;border-radius:12px;padding:16px 20px;margin:10px 0}.n{flex:1;font-size:19px}small{color:#69707f;display:block}button{font-size:16px;padding:9px 18px;border-radius:9px;border:1px solid #c9ced8;background:#fff}.켬{background:#1a8f4c;color:#fff}.승인{background:#d98a00;color:#fff}.끔{background:#8b2f39;color:#fff}pre{background:#fff;border:1px solid #dde1e8;border-radius:12px;padding:14px;font-size:14px;white-space:pre-wrap}"

class Page(BaseHTTPRequestHandler):
    def mine(self):                                # 주소가 정확히 내 컴퓨터일 때만 답한다
        if self.headers.get("Host") == "127.0.0.1:8300": return True
        self.send_error(403)
    def do_GET(self):
        if not self.mine(): return
        rules = json.loads(RULES.read_text(encoding="utf-8")); rows = ""
        for name, r in rules.items():
            if "mode" not in r: rows += f"<div class=r><div class=n>{name}<small>{html.escape(json.dumps(r, ensure_ascii=False))}</small></div></div>"; continue
            limit = " · ".join(f"{k} {v:,}" for k, v in r.items() if k not in ("mode", "설명"))
            rows += f"<form class=r method=post><div class=n>{html.escape(r['설명'])}<small>{name} {limit}</small></div><input type=hidden name=t value={TOKEN}><input type=hidden name=name value={name}>" + "".join(f"<button name=mode value={m} class='{m if m == r['mode'] else ''}'>{m}</button>" for m in MODES) + "</form>"
        logs = "\n".join(LOG.read_text(encoding="utf-8").splitlines()[-8:]) if LOG.exists() else "아직 없음"
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.send_header("X-Frame-Options", "DENY"); self.end_headers()
        self.wfile.write(f"<!doctype html><title>AI 권한 설정</title><style>{CSS}</style><h1>AI 권한 설정</h1>{rows}<h2>최근 기록</h2><pre>{html.escape(logs)}</pre>".encode())
    def do_POST(self):
        if not self.mine(): return
        q = urllib.parse.parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
        rules = json.loads(RULES.read_text(encoding="utf-8")); name, mode = q["name"][0], q["mode"][0]
        if q.get("t") == [TOKEN] and name in rules and mode in MODES:
            rules[name]["mode"] = mode; RULES.write_text(json.dumps(rules, ensure_ascii=False, indent=2), encoding="utf-8")
        self.send_response(303); self.send_header("Location", "/"); self.end_headers()
    def log_message(self, *a): pass

if __name__ == "__main__": print("http://127.0.0.1:8300"); HTTPServer(("127.0.0.1", 8300), Page).serve_forever()
