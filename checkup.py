"""연습용 검진 프로그램. 원래 있던 내 프로그램이라고 생각하면 된다. 사람과 수치는 모두 가짜다."""
import sqlite3, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DB, OUT = HERE / "checkup.db", HERE / "letters"
LIMIT = {"공복혈당": 126, "수축기혈압": 140, "LDL": 160}      # 연습용 기준. 실제 판정 기준은 병원 것을 쓴다

def db():
    new = not DB.exists()
    con = sqlite3.connect(DB)
    if new:
        con.execute("create table checkup(id integer primary key, day text, name text, phone text, 공복혈당 int, 수축기혈압 int, LDL int, sent int default 0)")
        con.executemany("insert into checkup(id,day,name,phone,공복혈당,수축기혈압,LDL) values(?,?,?,?,?,?,?)", [
            (101, "2026-12-28", "가나다", "010-0000-0001", 92, 118, 110), (102, "2026-12-28", "라마바", "010-0000-0002", 131, 122, 120),
            (103, "2026-12-28", "사아자", "010-0000-0003", 98, 151, 171), (104, "2026-12-28", "차카타", "010-0000-0004", 88, 116, 95),
            (105, "2026-12-29", "파하가", "010-0000-0005", 140, 135, 130)]
            + [(201 + i, "2026-12-30", f"가짜{i + 1}", f"010-0000-01{i:02d}", *v) for i, v in enumerate([(95, 144, 170), (130, 120, 165), (90, 118, 100), (99, 150, 172),
               (127, 142, 161), (92, 121, 168), (88, 110, 99), (135, 119, 163), (91, 146, 120), (97, 117, 175), (93, 125, 110), (89, 115, 90)])])
        con.commit()
    con.row_factory = sqlite3.Row
    return con

def day_list(day):
    return [dict(r) for r in db().execute("select * from checkup where day=? order by id", (day,))]

def over(row):
    return [k for k, v in LIMIT.items() if row[k] >= v]

def make_letter(cid):
    r = db().execute("select * from checkup where id=?", (cid,)).fetchone()
    if r is None: raise ValueError(f"{cid}번 검진이 없습니다")
    OUT.mkdir(exist_ok=True); path = OUT / f"{cid}.txt"
    body = "\n".join(f"- {k}: {r[k]}" + (" (재확인 필요)" if k in over(r) else "") for k in LIMIT)
    path.write_text(f"{r['name']} 님 검진 결과 안내\n\n{body}\n", encoding="utf-8")
    return path

def send(cid):
    if not (OUT / f"{cid}.txt").exists(): raise ValueError(f"{cid}번 결과지가 아직 없습니다")
    con = db(); con.execute("update checkup set sent=1 where id=?", (cid,)); con.commit()   # 연습용이라 보낸 표시만 한다

if __name__ == "__main__":
    if sys.argv[1] == "list": [print(r["id"], r["name"], "보냄" if r["sent"] else "대기") for r in day_list(sys.argv[2])]
    if sys.argv[1] == "letter": print(make_letter(int(sys.argv[2])))
