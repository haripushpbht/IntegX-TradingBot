import json
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

def _now():
    return datetime.now(timezone.utc).isoformat()

def init_db(path: str, starting_cash: float = 100000) -> None:
    db = Path(path)
    db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db) as con:
        con.execute("""CREATE TABLE IF NOT EXISTS scans (
            id INTEGER PRIMARY KEY AUTOINCREMENT, scanned_at TEXT NOT NULL,
            symbol TEXT NOT NULL, signal TEXT NOT NULL, price REAL,
            reason TEXT, metrics_json TEXT)""")
        con.execute("""CREATE TABLE IF NOT EXISTS paper_account (
            id INTEGER PRIMARY KEY CHECK(id=1), cash REAL NOT NULL,
            starting_cash REAL NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS paper_positions (
            symbol TEXT PRIMARY KEY, quantity REAL NOT NULL,
            avg_entry REAL NOT NULL, last_price REAL NOT NULL)""")
        con.execute("""CREATE TABLE IF NOT EXISTS paper_trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT, traded_at TEXT NOT NULL,
            symbol TEXT NOT NULL, side TEXT NOT NULL, quantity REAL NOT NULL,
            fill_price REAL NOT NULL, fee REAL NOT NULL, note TEXT)""")
        con.execute("INSERT OR IGNORE INTO paper_account(id,cash,starting_cash) VALUES(1,?,?)",
                    (float(starting_cash), float(starting_cash)))

def record_scan(path: str, symbol: str, result: dict) -> None:
    with sqlite3.connect(path) as con:
        con.execute("INSERT INTO scans(scanned_at,symbol,signal,price,reason,metrics_json) VALUES(?,?,?,?,?,?)",
            (_now(),symbol,result.get("signal"),result.get("close"),
             result.get("reason"),json.dumps(result)))

def execute_paper_signal(path: str, symbol: str, signal: str, price: float,
                         fee_rate: float = 0.001, slippage_rate: float = 0.001,
                         max_position_fraction: float = 0.10) -> str:
    """Simulate spot BUY/SELL only. Never connects to a broker or exchange account."""
    if price is None or price <= 0:
        return "Skipped: invalid price"
    with sqlite3.connect(path) as con:
        con.row_factory = sqlite3.Row
        account = con.execute("SELECT * FROM paper_account WHERE id=1").fetchone()
        position = con.execute("SELECT * FROM paper_positions WHERE symbol=?",(symbol,)).fetchone()
        if position:
            con.execute("UPDATE paper_positions SET last_price=? WHERE symbol=?",(float(price),symbol))
        if signal == "BUY" and position is None:
            cash = float(account["cash"])
            invested_value = con.execute(
                "SELECT COALESCE(SUM(quantity*last_price),0) FROM paper_positions").fetchone()[0]
            equity = cash + float(invested_value)
            budget = min(cash, equity * float(max_position_fraction))
            fill = float(price) * (1 + float(slippage_rate))
            qty = budget / (fill * (1 + float(fee_rate)))
            cost = qty * fill
            fee = cost * float(fee_rate)
            if qty > 0 and cost + fee <= cash:
                con.execute("UPDATE paper_account SET cash=cash-? WHERE id=1",(cost+fee,))
                con.execute("INSERT INTO paper_positions(symbol,quantity,avg_entry,last_price) VALUES(?,?,?,?)",
                            (symbol,qty,fill,float(price)))
                con.execute("INSERT INTO paper_trades(traded_at,symbol,side,quantity,fill_price,fee,note) VALUES(?,?,?,?,?,?,?)",
                            (_now(),symbol,"BUY",qty,fill,fee,"Simulated paper entry"))
                return f"Paper BUY: {qty:.6f} units at {fill:.4f}"
        elif signal == "SELL" and position is not None:
            fill = float(price) * (1 - float(slippage_rate))
            qty = float(position["quantity"])
            proceeds = qty * fill
            fee = proceeds * float(fee_rate)
            con.execute("UPDATE paper_account SET cash=cash+? WHERE id=1",(proceeds-fee,))
            con.execute("DELETE FROM paper_positions WHERE symbol=?",(symbol,))
            con.execute("INSERT INTO paper_trades(traded_at,symbol,side,quantity,fill_price,fee,note) VALUES(?,?,?,?,?,?,?)",
                        (_now(),symbol,"SELL",qty,fill,fee,"Simulated paper exit"))
            return f"Paper SELL: {qty:.6f} units at {fill:.4f}"
        return "No paper order (signal/position rules)"

def get_scans(path: str, limit: int = 200) -> list[dict]:
    if not Path(path).exists(): return []
    with sqlite3.connect(path) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT * FROM scans ORDER BY id DESC LIMIT ?",(limit,)).fetchall()
        return [dict(row) for row in rows]

def get_portfolio(path: str) -> dict:
    if not Path(path).exists(): return {"cash":0,"equity":0,"positions":[],"trades":[]}
    with sqlite3.connect(path) as con:
        con.row_factory = sqlite3.Row
        account = con.execute("SELECT * FROM paper_account WHERE id=1").fetchone()
        if account is None: return {"cash":0,"equity":0,"positions":[],"trades":[]}
        positions = [dict(r) for r in con.execute("SELECT * FROM paper_positions ORDER BY symbol").fetchall()]
        trades = [dict(r) for r in con.execute("SELECT * FROM paper_trades ORDER BY id DESC LIMIT 100").fetchall()]
        market_value = sum(p["quantity"]*p["last_price"] for p in positions)
        return {"cash":account["cash"],"starting_cash":account["starting_cash"],
                "market_value":market_value,"equity":account["cash"]+market_value,
                "pnl":account["cash"]+market_value-account["starting_cash"],
                "positions":positions,"trades":trades}
