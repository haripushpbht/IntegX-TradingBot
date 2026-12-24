import json
from pathlib import Path
from quant.data import fetch_market_data
from quant.strategy import latest_signal, backtest
from quant.paper import init_db, record_scan

def main():
    config = json.loads(Path("config.json").read_text(encoding="utf-8"))
    db_path = config.get("database","data/paper_trader.db")
    init_db(db_path)
    market = fetch_market_data(config)
    if not market:
        print("No market data retrieved. Check provider availability.")
        return
    for symbol, frame in market.items():
        signal = latest_signal(frame)
        test = backtest(frame,config.get("fee_rate",0.001),
                        config.get("slippage_rate",0.001),
                        config.get("starting_cash",100000))
        signal.update({"backtest_return_pct":round(test["return_pct"],2),
                       "backtest_max_drawdown_pct":round(test["max_drawdown_pct"],2),
                       "backtest_trades":test["trades"]})
        record_scan(db_path,symbol,signal)
        print(f"{symbol:22} {signal['signal']:8} price={signal.get('close')} RSI={signal.get('rsi14')} | {signal['reason']}")
        print(f"  Historical simulation only: return={test['return_pct']:.2f}% max drawdown={test['max_drawdown_pct']:.2f}% trades={test['trades']}")
if __name__ == "__main__": main()
