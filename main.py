"""Run the ICT/SMC backtest on synthetic data and save charts + results."""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from src.data import generate_ohlc
from src.strategy import generate_signals, detect_fvgs, detect_order_blocks
from src.backtest import compute_metrics

os.makedirs("docs/images", exist_ok=True)
data = generate_ohlc(n=3000, seed=42)
trades, counts = generate_signals(data, rr=2.0)
m = compute_metrics(trades, risk_pct=1.0)
results = {**counts, **{k: v for k, v in m.items() if not k.endswith("curve")}}
print(json.dumps(results, indent=2))
with open("results.json", "w") as f:
    json.dump(results, f, indent=2)

# 1) Equity curve
plt.figure(figsize=(10, 4.2))
plt.plot(m["equity_curve"], color="#1565c0", lw=1.8)
plt.fill_between(range(len(m["equity_curve"])), m["equity_curve"], m["start_equity"],
                 color="#1565c0", alpha=0.12)
plt.title("Equity Curve — ICT/SMC Strategy (1% risk/trade, synthetic data)")
plt.xlabel("Trade #"); plt.ylabel("Equity ($)")
plt.grid(alpha=0.3); plt.tight_layout()
plt.savefig("docs/images/equity_curve.png", dpi=150); plt.close()

# 2) Drawdown
plt.figure(figsize=(10, 3.6))
plt.fill_between(range(len(m["drawdown_curve"])), m["drawdown_curve"], 0, color="#c62828", alpha=0.55)
plt.title(f"Drawdown (max {m['max_drawdown_pct']}%)")
plt.xlabel("Trade #"); plt.ylabel("Drawdown (%)")
plt.grid(alpha=0.3); plt.tight_layout()
plt.savefig("docs/images/drawdown.png", dpi=150); plt.close()

# 3) Price with entries/exits + zones (last 600 bars)
o, h, l, c = data["open"], data["high"], data["low"], data["close"]
start = len(c) - 600
plt.figure(figsize=(12, 5))
x = np.arange(start, len(c))
plt.plot(x, c[start:], color="#37474f", lw=1.1, label="Close")
for z in detect_fvgs(o, h, l, c):
    if z["index"] >= start:
        col = "#2e7d32" if z["type"] == "bullish" else "#c62828"
        plt.axhspan(z["bottom"], z["top"], xmin=(z["index"]-start)/600,
                    xmax=min(1, (z["index"]-start+40)/600), color=col, alpha=0.13)
for t in trades:
    if t["entry_index"] >= start:
        col = "#2e7d32" if t["direction"] == "bullish" else "#c62828"
        marker = "^" if t["direction"] == "bullish" else "v"
        plt.scatter([t["entry_index"]], [t["entry"]], color=col, marker=marker, s=70, zorder=5)
        plt.scatter([t["exit_index"]], [t["tp"] if t["outcome"] == "win" else t["sl"]],
                    color=col, marker="x", s=60, zorder=5)
plt.title("Price, FVG zones, entries (▲▼) and exits (×) — last 600 bars (synthetic)")
plt.xlabel("Bar"); plt.ylabel("Price"); plt.legend(); plt.grid(alpha=0.3); plt.tight_layout()
plt.savefig("docs/images/trades_chart.png", dpi=150); plt.close()
print("charts saved")
