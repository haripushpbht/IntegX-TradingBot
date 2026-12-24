import json
from pathlib import Path
import pandas as pd
import streamlit as st
from quant.paper import get_scans

config = json.loads(Path("config.json").read_text(encoding="utf-8"))
st.set_page_config(page_title="Kapil AI Quant Trader",layout="wide")
st.title("Kapil AI Quant Trader")
st.caption("Research prototype | Virtual/paper mode only | No live orders")
st.warning("Experimental signals are not financial advice. Historical backtests do not predict future returns.")
rows = get_scans(config.get("database","data/paper_trader.db"))
if not rows: st.info("No scan history yet. Install requirements and run: python run.py")
else:
    df = pd.DataFrame(rows)
    a,b,c = st.columns(3)
    a.metric("Recorded scans",len(df)); b.metric("Symbols",df["symbol"].nunique())
    c.metric("Latest scan",str(df.iloc[0]["scanned_at"])[:19])
    st.subheader("Latest market signals")
    latest = df.drop_duplicates("symbol",keep="first")
    st.dataframe(latest[["symbol","signal","price","reason","scanned_at"]],use_container_width=True,hide_index=True)
    st.subheader("Scan history")
    st.dataframe(df[["scanned_at","symbol","signal","price","reason"]],use_container_width=True,hide_index=True)
