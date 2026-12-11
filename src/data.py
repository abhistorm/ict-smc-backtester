"""Synthetic OHLC generation (labelled synthetic — not real market data)."""
import numpy as np

def generate_ohlc(n=3000, seed=42, start_price=100.0):
    """Regime-switching geometric Brownian motion with intraday-style bars.

    Regimes alternate between bullish drift, bearish drift and range so that
    market-structure shifts, order blocks and fair value gaps actually occur.
    Returns dict of numpy arrays: open, high, low, close, volume.
    """
    rng = np.random.default_rng(seed)
    closes = np.empty(n); closes[0] = start_price
    regime_len = 220
    drifts = [0.0016, -0.0014, 0.0001, 0.0019, -0.0017, 0.0000]
    vols   = [0.006, 0.007, 0.004, 0.008, 0.007, 0.0035]
    for i in range(1, n):
        r = (i // regime_len) % len(drifts)
        shock = rng.normal(drifts[r], vols[r])
        # occasional impulse candle (creates FVGs / displacement)
        if rng.random() < 0.02:
            shock += rng.choice([-1, 1]) * rng.uniform(0.012, 0.025)
        closes[i] = closes[i-1] * np.exp(shock)
    opens = np.empty(n); opens[0] = start_price
    opens[1:] = closes[:-1] * np.exp(rng.normal(0, 0.0015, n-1))
    body_hi = np.maximum(opens, closes); body_lo = np.minimum(opens, closes)
    wick = np.abs(rng.normal(0, 0.0028, n)) * closes
    highs = body_hi + wick * rng.uniform(0.3, 1.0, n)
    lows  = body_lo - wick * rng.uniform(0.3, 1.0, n)
    volume = (rng.lognormal(10, 0.45, n) * (1 + 40*np.abs(np.diff(closes, prepend=closes[0]))/closes)).astype(int)
    return {"open": opens, "high": highs, "low": lows, "close": closes, "volume": volume}

def swing_points(high, low, left=3, right=3):
    """Fractal swing highs/lows. Returns (swing_high_idx, swing_low_idx)."""
    sh, sl = [], []
    for i in range(left, len(high)-right):
        if high[i] == high[i-left:i+right+1].max() and (high[i-left:i] < high[i]).all():
            sh.append(i)
        if low[i] == low[i-left:i+right+1].min() and (low[i-left:i] > low[i]).all():
            sl.append(i)
    return np.array(sh), np.array(sl)
