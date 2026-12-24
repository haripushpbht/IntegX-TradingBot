import json, sqlite3
from pathlib import Path
from datetime import datetime, timezone

def init_db(path: str) -> None:
    db = Path(path); db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT, scanned_at TEXT NOT NULL,
            symbol TEXT NOT NULL, signal TEXT NOT NULL, price REAL,
            reason TEXT, metrics_json TEXT)""")

def record_scan(path: str, symbol: str, result: dict) -> None:
    with sqlite3.connect(path) as con:
        con.execute("INSERT INTO scans(scanned_at,symbol,signal,price,reason,metrics_json) VALUES(?,?,?,?,?,?)",
            (datetime.now(timezone.utc).isoformat(),symbol,result.get("signal"),
             result.get("close"),result.get("reason"),json.dumps(result)))

def get_scans(path: str, limit: int = 200) -> list[dict]:
    if not Path(path).exists(): return []
    with sqlite3.connect(path) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT * FROM scans ORDER BY id DESC LIMIT ?",(limit,)).fetchall()
        return [dict(row) for row in rows]
