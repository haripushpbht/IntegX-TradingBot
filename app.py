import json
from pathlib import Path
import pandas as pd
import streamlit as st
from quant.paper import get_scans, get_portfolio

config = json.loads(Path("config.json").read_text(encoding="utf-8"))
db_path = config.get("database","data/paper_trader.db")
st.set_page_config(page_title="Kapil AI Quant Trader",layout="wide")
st.title("Kapil AI Quant Trader")
st.caption("Research prototype | Virtual/paper mode only | No live orders")
st.warning("Experimental signals are not financial advice. Historical backtests do not predict future returns.")
portfolio = get_portfolio(db_path)
a,b,c,d = st.columns(4)
a.metric("Virtual starting cash",f"{portfolio.get('starting_cash',config.get('starting_cash',100000)):,.2f}")
b.metric("Virtual cash",f"{portfolio['cash']:,.2f}")
c.metric("Portfolio equity",f"{portfolio['equity']:,.2f}")
d.metric("Unrealized + realized P/L",f"{portfolio.get('pnl',0):,.2f}")
st.subheader("Open virtual positions")
if portfolio["positions"]:
    st.dataframe(pd.DataFrame(portfolio["positions"]),use_container_width=True,hide_index=True)
else:
    st.info("No open virtual positions yet.")
st.subheader("Latest market signals")
rows = get_scans(db_path)
if not rows:
    st.info("No scan history yet. Install requirements and run: python run.py")
else:
    df = pd.DataFrame(rows)
    latest = df.drop_duplicates("symbol",keep="first")
    st.dataframe(latest[["symbol","signal","price","reason","scanned_at"]],use_container_width=True,hide_index=True)
    st.subheader("Paper trade ledger")
    if portfolio["trades"]:
        st.dataframe(pd.DataFrame(portfolio["trades"]),use_container_width=True,hide_index=True)
    else:
        st.info("No simulated trades have been generated.")
    st.subheader("Scan history")
    st.dataframe(df[["scanned_at","symbol","signal","price","reason"]],use_container_width=True,hide_index=True)
