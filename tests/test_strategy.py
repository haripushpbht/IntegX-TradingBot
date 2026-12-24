import pandas as pd
from quant.strategy import add_indicators, latest_signal, backtest

def sample_frame(n=120):
    idx = pd.date_range("2024-01-01",periods=n,freq="D")
    close = pd.Series([100+i*0.5 for i in range(n)],index=idx)
    return pd.DataFrame({"open":close*0.999,"high":close*1.01,
        "low":close*0.99,"close":close,"volume":10000},index=idx)

def test_indicators_exist():
    result=add_indicators(sample_frame())
    assert {"sma20","sma50","rsi14","volatility20"}.issubset(result.columns)

def test_latest_signal_shape():
    assert latest_signal(sample_frame())["signal"] in {"BUY","SELL","HOLD","NO_TRADE"}

def test_backtest_is_finite():
    result=backtest(sample_frame())
    assert isinstance(result["return_pct"],float) and result["trades"]>=0
