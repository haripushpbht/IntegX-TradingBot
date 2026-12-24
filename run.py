import json
from pathlib import Path
from quant.data import fetch_market_data
from quant.strategy import latest_signal, backtest
from quant.paper import init_db, record_scan, execute_paper_signal, get_portfolio

def main():
    config = json.loads(Path("config.json").read_text(encoding="utf-8"))
    db_path = config.get("database","data/paper_trader.db")
    init_db(db_path, config.get("starting_cash",100000))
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
        paper_action = execute_paper_signal(
            db_path,symbol,signal.get("signal"),signal.get("close"),
            config.get("fee_rate",0.001),config.get("slippage_rate",0.001),
            config.get("max_position_fraction",0.10))
        print(f"{symbol:22} {signal['signal']:8} price={signal.get('close')} RSI={signal.get('rsi14')} | {signal['reason']}")
        print(f"  {paper_action}")
        print(f"  Historical simulation only: return={test['return_pct']:.2f}% max drawdown={test['max_drawdown_pct']:.2f}% trades={test['trades']}")
    portfolio = get_portfolio(db_path)
    print(f"Paper portfolio: cash={portfolio['cash']:.2f} equity={portfolio['equity']:.2f} P/L={portfolio['pnl']:.2f}")

if __name__ == "__main__": main()
