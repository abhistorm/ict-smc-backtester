"""Backtest metrics from a list of trades (R-multiple based)."""
import numpy as np

def compute_metrics(trades, risk_pct=1.0, start_equity=10000.0):
    if not trades:
        return {"trades": 0}
    r = np.array([t["pnl_r"] for t in trades])
    wins, losses = r[r > 0], r[r < 0]
    equity = [start_equity]
    for x in r:
        equity.append(equity[-1] * (1 + risk_pct/100 * x))
    equity = np.array(equity)
    peak = np.maximum.accumulate(equity)
    dd = (equity - peak) / peak * 100
    gross_win, gross_loss = wins.sum(), abs(losses.sum())
    # max consecutive losses
    streak = max_streak = 0
    for x in r:
        streak = streak+1 if x < 0 else 0
        max_streak = max(max_streak, streak)
    return {
        "trades": int(len(r)),
        "wins": int(len(wins)), "losses": int(len(losses)),
        "win_rate_pct": round(float(len(wins)/len(r)*100), 2),
        "profit_factor": round(float(gross_win/gross_loss), 3) if gross_loss else None,
        "expectancy_r": round(float(r.mean()), 3),
        "total_r": round(float(r.sum()), 2),
        "max_drawdown_pct": round(float(dd.min()), 2),
        "max_consecutive_losses": int(max_streak),
        "start_equity": start_equity,
        "final_equity": round(float(equity[-1]), 2),
        "return_pct": round(float((equity[-1]/start_equity-1)*100), 2),
        "equity_curve": equity.tolist(),
        "drawdown_curve": dd.tolist(),
    }
