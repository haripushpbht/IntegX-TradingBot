# Kapil AI Quant Trader (IntegX)

A research-first, PAPER-TRADING-ONLY quantitative trading prototype. It downloads public market candles, calculates indicators, generates transparent signals, applies portfolio limits, and records simulated research scans in SQLite.

## Safety boundary
- No broker or exchange credentials are requested or used.
- No live orders can be placed by this project.
- Signals are experimental, not financial advice or profit guarantees.
- Historical backtests can mislead; account for fees, slippage, data quality and out-of-sample performance. The virtual ledger is a simplified simulation, not a broker account.

## First prototype
- Indian/US-listed shares and ETFs via Yahoo Finance (unofficial convenience feed).
- Crypto spot candles via public Binance market data through CCXT.
- Baseline strategy: SMA 20/50 trend filter plus RSI confirmation.
- Backtesting with configurable fee and slippage assumptions.
- Virtual portfolio with simulated BUY/SELL fills, fees, slippage, cash, positions and trade ledger.
- Streamlit dashboard and scheduled GitHub Actions research scan.

## Windows setup
1. Install Python 3.11 or newer.
2. Clone this repository.
3. Run: python -m venv .venv
4. Activate: .venv\Scripts\activate
5. Install: python -m pip install -r requirements.txt
6. Run scan: python run.py
7. Dashboard: streamlit run app.py

## Default watchlist
NSE: RELIANCE.NS, TCS.NS, NIFTYBEES.NS; US: SPY, QQQ; Crypto: BTC/USDT, ETH/USDT. Edit config.json to change it.

## Limitations
This is a baseline research scaffold, not an autonomous profitable trader. It does not perfectly model taxes, dividends, corporate actions, funding, borrow costs, liquidity, market impact, outages or every order type. Data may be delayed, incomplete, rate-limited or revised. The backtest is a simplified close-signal/next-open simulation. No live execution is implemented.
