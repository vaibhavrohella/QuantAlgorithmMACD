## AlgorithmMACD

Python backtesting and simple signal scripts that use the `backtesting` framework and `ta` library (no TA-Lib required) to trade on MACD + candlestick heuristics.

### Requirements
Install dependencies (Python 3.10+ recommended):
```
pip install -r requirements.txt
```

### Files
- `backtest.py` and `backtest2-6.py`: Backtesting variants using MACD, EMA-200, and basic candlestick pattern flags (hammer, shooting star, morning/evening star).
- `main.py`: Downloads hourly data with yfinance (clamped to last ~720 days), computes the same indicators, emits signals, and simulates P/L.
- `mainbroker4.py`, `Krakenbroker.py`: Broker-related helpers (see code for details).
- `creds.py`: Expected to hold credentials (not committed here).

### Running backtests
```
python backtest.py
```
Each backtest script can also be run directly (e.g., `python backtest3.py`), and many include simple parameter optimization via the `backtesting` library.

### Running the live-style signal script
`main.py` loops over a list of tickers, fetches hourly data (yfinance 1h data is limited to ~730 days), computes indicators, generates signals, and prints a simple P/L simulation.
```
python main.py
```
Notes:
- If yfinance cannot return data for a ticker/range, that ticker is skipped.
- Adjust `startdate`, `enddate`, and `stocks` in `main.py` as needed.

### Candlestick detection (custom, lightweight)
TA-Lib is not used. Candle patterns are detected with small numpy helpers:
- Hammer, Shooting Star: shadow/body proportions.
- Morning Star, Evening Star: three-candle sequences with mid-body checks.

### Indicators
Implemented with `ta`:
- EMA-200 (`EMAIndicator`)
- MACD line, signal, histogram (`MACD.macd()`, `macd_signal()`, `macd_diff()`)

### Outputs
Most scripts print stats to stdout; `main.py` also writes `file.csv` with computed columns and signals.

### Troubleshooting
- yfinance 1h data requires the requested window to be within the last ~730 days; widen/narrow `startdate`/`enddate` accordingly.
- Ensure packages are installed in your active Python environment.

