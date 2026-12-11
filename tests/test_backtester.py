import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from src.data import generate_ohlc, swing_points
from src.strategy import detect_fvgs, detect_order_blocks, market_structure_shifts, generate_signals
from src.backtest import compute_metrics


import unittest

class Tests(unittest.TestCase):
    def test_ohlc_consistency(self):
        d = generate_ohlc(500, seed=1)
        assert (d["high"] >= np.maximum(d["open"], d["close"])).all()
        assert (d["low"] <= np.minimum(d["open"], d["close"])).all()
        assert len(d["close"]) == 500

    def test_deterministic_seed(self):
        a, b = generate_ohlc(200, seed=7), generate_ohlc(200, seed=7)
        assert np.allclose(a["close"], b["close"])

    def test_bullish_fvg_detected(self):
        o = np.array([10., 10.2, 11.5, 12.]); c = np.array([10.2, 11.5, 12., 12.1])
        h = np.array([10.3, 11.6, 12.1, 12.2]); l = np.array([9.9, 10.1, 11.8, 11.9])
        fvgs = detect_fvgs(o, h, l, c, min_gap_atr=0)
        assert any(f["type"] == "bullish" for f in fvgs)

    def test_bearish_fvg_detected(self):
        o = np.array([12., 11.8, 10.5, 10.]); c = np.array([11.8, 10.5, 10., 9.9])
        h = np.array([12.1, 11.9, 10.2, 10.1]); l = np.array([11.7, 10.4, 9.9, 9.8])
        fvgs = detect_fvgs(o, h, l, c, min_gap_atr=0)
        assert any(f["type"] == "bearish" for f in fvgs)

    def test_swing_points(self):
        high = np.array([1,2,3,9,3,2,1,2,3], dtype=float)
        low  = np.array([9,8,7,1,7,8,9,8,7], dtype=float)
        sh, sl = swing_points(high, low, left=2, right=2)
        assert 3 in sh and 3 in sl

    def test_shifts_and_signals_run(self):
        d = generate_ohlc(3000, seed=42)
        shifts = market_structure_shifts(d["high"], d["low"], d["close"])
        assert len(shifts) > 0
        trades, counts = generate_signals(d)
        assert counts["fvgs"] > 0 and counts["order_blocks"] > 0
        for t in trades:
            assert t["outcome"] in ("win", "loss")
            assert t["pnl_r"] in (2.0, -1.0)
            assert t["exit_index"] >= t["entry_index"]

    def test_no_overlapping_trades(self):
        d = generate_ohlc(3000, seed=42)
        trades, _ = generate_signals(d)
        for a, b in zip(trades, trades[1:]):
            assert b["entry_index"] > a["exit_index"]

    def test_metrics_math(self):
        trades = [{"pnl_r": 2.0}, {"pnl_r": -1.0}, {"pnl_r": 2.0}, {"pnl_r": -1.0}]
        m = compute_metrics(trades, risk_pct=1.0, start_equity=10000)
        assert m["win_rate_pct"] == 50.0
        assert m["profit_factor"] == 2.0
        assert m["total_r"] == 2.0
        assert m["max_consecutive_losses"] == 1

    def test_metrics_empty(self):
        assert compute_metrics([])["trades"] == 0

if __name__ == '__main__':
    unittest.main()
