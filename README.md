# ICT/SMC Strategy Backtester

A Python backtester for **ICT (Inner Circle Trader) / Smart Money Concepts (SMC)** trading logic: market structure shifts, order blocks, and fair value gaps (FVGs), with full performance metrics — win rate, profit factor, expectancy in R, max drawdown, and equity curve.

> **Data note:** the bundled run uses **synthetic OHLC data** (regime-switching geometric Brownian motion with impulse candles, generated in `src/data.py`) so the project is fully reproducible offline. It is labelled synthetic everywhere and is **not** real market data or a claim of live profitability. Point the same engine at real OHLC to test on actual markets.

## Strategy logic

1. **Market Structure Shift (MSS):** price closes beyond the most recent fractal swing high/low.
2. **Zone identification:** same-direction **fair value gaps** (3-candle imbalance) and **order blocks** (last opposing candle before displacement) near the shift.
3. **Entry:** limit-style entry on retracement into the zone midpoint (max 40 bars wait).
4. **Risk:** stop-loss beyond the zone, take-profit at **1:2 reward-to-risk**, 1% account risk per trade, one position at a time (no overlapping trades).

## Results (synthetic data, 3,000 bars, seed 42)

| Metric | Value |
|---|---|
| FVGs detected | 810 |
| Order blocks detected | 163 |
| Market structure shifts | 201 |
| Trades taken | 110 |
| Win rate | **37.27%** (41W / 69L) |
| Profit factor | **1.188** |
| Expectancy | **+0.118 R / trade** |
| Total | **+13.0 R** |
| Max drawdown | **−14.98%** |
| Max consecutive losses | 9 |
| Equity ($10,000 start, 1% risk) | **$11,257.33 (+12.57%)** |

A sub-40% win rate with positive expectancy is exactly the ICT/SMC profile: small controlled losses, 2R winners.

### Equity curve
![Equity curve](docs/images/equity_curve.png)
*Equity growth at 1% risk per trade across 110 trades (synthetic data).*

### Drawdown
![Drawdown](docs/images/drawdown.png)
*Drawdown profile; worst peak-to-trough −14.98%.*

### Trades on chart
![Trades chart](docs/images/trades_chart.png)
*Last 600 bars: FVG zones shaded, entries marked ▲/▼, exits ×.*

## Project structure

```
src/data.py       Synthetic OHLC generation + fractal swing points
src/strategy.py   FVG / order block / MSS detection + signal generation
src/backtest.py   Metrics: win rate, profit factor, drawdown, equity curve
main.py           Runs backtest, writes results.json + charts
tests/            9 unit tests
```

## Run it

```bash
pip install -r requirements.txt
python main.py
python -m unittest discover -s tests
```

## Tech
Python, NumPy, Matplotlib. No external data or API keys needed.

## Author
**Abhinav Gupta** — M.Tech Data Science & AI, IIT Patna · Founder, Healthcare AI · [github.com/abhistorm](https://github.com/abhistorm)

## License
MIT
