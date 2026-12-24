from __future__ import annotations
import numpy as np
import pandas as pd

def add_indicators(frame: pd.DataFrame) -> pd.DataFrame:
    data = frame.copy()
    close = data["close"].astype(float)
    data["sma20"] = close.rolling(20).mean()
    data["sma50"] = close.rolling(50).mean()
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(14).mean()
    loss = (-delta.clip(upper=0)).rolling(14).mean()
    rs = gain / loss.replace(0, np.nan)
    rsi = 100 - (100 / (1 + rs))
    rsi = rsi.mask((loss == 0) & (gain > 0), 100.0)
    rsi = rsi.mask((loss == 0) & (gain == 0), 50.0)
    data["rsi14"] = rsi
    data["returns"] = close.pct_change()
    data["volatility20"] = data["returns"].rolling(20).std() * np.sqrt(252)
    return data

def latest_signal(frame: pd.DataFrame) -> dict:
    data = add_indicators(frame).dropna()
    if len(data) < 2: return {"signal": "NO_TRADE", "reason": "Not enough history"}
    row = data.iloc[-1]
    if row["close"] > row["sma20"] > row["sma50"] and 45 <= row["rsi14"] <= 70:
        signal, reason = "BUY", "Uptrend confirmed; RSI is in configured momentum band"
    elif row["close"] < row["sma20"] < row["sma50"] and row["rsi14"] < 55:
        signal, reason = "SELL", "Downtrend filter triggered"
    else: signal, reason = "HOLD", "Trend/momentum conditions are not aligned"
    return {"signal":signal,"reason":reason,"close":float(row["close"]),
            "sma20":float(row["sma20"]),"sma50":float(row["sma50"]),
            "rsi14":float(row["rsi14"]),
            "volatility20":float(row["volatility20"]) if pd.notna(row["volatility20"]) else None,
            "timestamp":str(data.index[-1])}

def backtest(frame: pd.DataFrame, fee_rate: float = 0.001,
             slippage_rate: float = 0.001, starting_cash: float = 100000) -> dict:
    """Long-only baseline. Signal at close; simulated execution at next bar open."""
    data = add_indicators(frame).dropna().copy()
    if len(data) < 3:
        return {"trades":0,"return_pct":0.0,"max_drawdown_pct":0.0,"equity":[]}
    cash, units, trades = float(starting_cash), 0.0, 0
    equity_curve = []
    for i in range(len(data)-1):
        row, nxt = data.iloc[i], data.iloc[i+1]
        buy = row["close"] > row["sma20"] > row["sma50"] and 45 <= row["rsi14"] <= 70
        sell = row["close"] < row["sma20"] < row["sma50"] and row["rsi14"] < 55
        px = float(nxt["open"])
        if buy and units == 0:
            fill = px * (1 + slippage_rate)
            units = (cash * 0.95) / (fill * (1 + fee_rate))
            cash -= units * fill * (1 + fee_rate)
            trades += 1
        elif sell and units > 0:
            fill = px * (1 - slippage_rate)
            cash += units * fill * (1 - fee_rate)
            units = 0.0
            trades += 1
        equity_curve.append(cash + units * float(nxt["close"]))
    if units > 0:
        cash += units * float(data.iloc[-1]["close"]) * (1 - fee_rate)
    final_value = cash
    values = np.array([starting_cash] + equity_curve + [final_value], dtype=float)
    peaks = np.maximum.accumulate(values)
    drawdown = (values / peaks - 1) * 100
    return {"trades":trades,"return_pct":(final_value/starting_cash-1)*100,
            "max_drawdown_pct":float(drawdown.min()),"final_value":final_value,
            "equity":[round(float(x),2) for x in values]}
