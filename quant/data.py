from __future__ import annotations
from datetime import datetime, timedelta, timezone
import pandas as pd
import yfinance as yf
import ccxt

def fetch_stock(symbol: str, days: int = 365, interval: str = "1d") -> pd.DataFrame:
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    frame = yf.download(symbol, start=start, end=end, interval=interval,
                        auto_adjust=True, progress=False, threads=False)
    if frame is None or frame.empty:
        return pd.DataFrame()
    if isinstance(frame.columns, pd.MultiIndex):
        frame.columns = frame.columns.get_level_values(0)
    frame = frame.rename(columns=str.lower)
    required = ["open", "high", "low", "close", "volume"]
    if not set(required).issubset(frame.columns):
        return pd.DataFrame()
    return frame[required].dropna()

def fetch_crypto(symbol: str, days: int = 365, timeframe: str = "1d") -> pd.DataFrame:
    exchange = ccxt.binance({"enableRateLimit": True})
    since = int((datetime.now(timezone.utc) - timedelta(days=days)).timestamp() * 1000)
    rows = exchange.fetch_ohlcv(symbol, timeframe=timeframe, since=since, limit=1000)
    if not rows:
        return pd.DataFrame()
    frame = pd.DataFrame(rows, columns=["timestamp", "open", "high", "low", "close", "volume"])
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], unit="ms", utc=True)
    return frame.set_index("timestamp").astype(float).dropna()

def fetch_market_data(config: dict) -> dict[str, pd.DataFrame]:
    result = {}
    days, interval = int(config.get("lookback_days", 365)), config.get("interval", "1d")
    for symbol in config.get("watchlist", {}).get("stocks", []):
        try:
            data = fetch_stock(symbol, days, interval)
            if not data.empty: result[f"STOCK:{symbol}"] = data
            else: print(f"[WARN] No stock data for {symbol}")
        except Exception as exc: print(f"[WARN] Stock data failed for {symbol}: {exc}")
    for symbol in config.get("watchlist", {}).get("crypto", []):
        try:
            data = fetch_crypto(symbol, days, interval)
            if not data.empty: result[f"CRYPTO:{symbol}"] = data
            else: print(f"[WARN] No crypto data for {symbol}")
        except Exception as exc: print(f"[WARN] Crypto data failed for {symbol}: {exc}")
    return result
