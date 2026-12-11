"""ICT/SMC concepts: market structure shift (MSS), order blocks, FVGs."""
import numpy as np
from .data import swing_points

def detect_fvgs(o, h, l, c, min_gap_atr=0.15):
    """3-candle fair value gaps. Returns list of dicts."""
    atr = np.convolve(h-l, np.ones(14)/14, mode="same")
    fvgs = []
    for i in range(1, len(c)-1):
        if l[i+1] > h[i-1] and (l[i+1]-h[i-1]) > min_gap_atr*atr[i]:
            fvgs.append({"index": i, "type": "bullish", "top": float(l[i+1]), "bottom": float(h[i-1])})
        elif h[i+1] < l[i-1] and (l[i-1]-h[i+1]) > min_gap_atr*atr[i]:
            fvgs.append({"index": i, "type": "bearish", "top": float(l[i-1]), "bottom": float(h[i+1])})
    return fvgs

def detect_order_blocks(o, h, l, c, displacement_atr=1.1):
    """Last opposing candle before a displacement move."""
    atr = np.convolve(h-l, np.ones(14)/14, mode="same")
    obs = []
    for i in range(1, len(c)-2):
        body_next = abs(c[i+1]-o[i+1])
        if c[i] < o[i] and c[i+1] > o[i+1] and body_next > displacement_atr*atr[i] and c[i+2] > h[i]:
            obs.append({"index": i, "type": "bullish", "top": float(h[i]), "bottom": float(l[i])})
        elif c[i] > o[i] and c[i+1] < o[i+1] and body_next > displacement_atr*atr[i] and c[i+2] < l[i]:
            obs.append({"index": i, "type": "bearish", "top": float(h[i]), "bottom": float(l[i])})
    return obs

def market_structure_shifts(h, l, c):
    """Close beyond the most recent swing high/low = MSS/BOS event."""
    sh, sl = swing_points(h, l)
    events, last_sh, last_sl = [], None, None
    shi = sli = 0
    for i in range(len(c)):
        while shi < len(sh) and sh[shi] < i:
            last_sh = (int(sh[shi]), float(h[sh[shi]])); shi += 1
        while sli < len(sl) and sl[sli] < i:
            last_sl = (int(sl[sli]), float(l[sl[sli]])); sli += 1
        if last_sh and c[i] > last_sh[1]:
            events.append({"index": i, "type": "bullish", "level": last_sh[1]}); last_sh = None
        elif last_sl and c[i] < last_sl[1]:
            events.append({"index": i, "type": "bearish", "level": last_sl[1]}); last_sl = None
    return events

def generate_signals(data, rr=2.0, max_wait=40):
    """MSS in a direction, then enter on retracement into a same-direction
    FVG or order block formed near the shift. SL beyond zone, TP at rr."""
    o, h, l, c = data["open"], data["high"], data["low"], data["close"]
    fvgs = detect_fvgs(o, h, l, c); obs = detect_order_blocks(o, h, l, c)
    shifts = market_structure_shifts(h, l, c)
    zones = sorted(fvgs + obs, key=lambda z: z["index"])
    trades, busy_until = [], -1
    for s in shifts:
        i, direction = s["index"], s["type"]
        if i <= busy_until:
            continue
        # nearest same-direction zone formed within 15 bars before/after shift
        cand = [z for z in zones if z["type"] == direction and abs(z["index"]-i) <= 15]
        if not cand:
            continue
        z = min(cand, key=lambda z: abs(z["index"]-i))
        entry_level = (z["top"] + z["bottom"]) / 2
        for j in range(i+1, min(i+1+max_wait, len(c))):
            touched = l[j] <= entry_level if direction == "bullish" else h[j] >= entry_level
            if not touched:
                continue
            entry = entry_level
            sl = z["bottom"]*0.999 if direction == "bullish" else z["top"]*1.001
            risk = abs(entry-sl)
            if risk <= 0:
                break
            tp = entry + rr*risk if direction == "bullish" else entry - rr*risk
            exit_idx, exit_price, outcome = None, None, None
            for k in range(j, len(c)):
                if direction == "bullish":
                    if l[k] <= sl: exit_idx, exit_price, outcome = k, sl, "loss"; break
                    if h[k] >= tp: exit_idx, exit_price, outcome = k, tp, "win"; break
                else:
                    if h[k] >= sl: exit_idx, exit_price, outcome = k, sl, "loss"; break
                    if l[k] <= tp: exit_idx, exit_price, outcome = k, tp, "win"; break
            if exit_idx is None:
                break
            pnl_r = rr if outcome == "win" else -1.0
            trades.append({"direction": direction, "signal_index": i, "entry_index": j,
                           "exit_index": exit_idx, "entry": float(entry), "sl": float(sl),
                           "tp": float(tp), "outcome": outcome, "pnl_r": pnl_r})
            busy_until = exit_idx
            break
    return trades, {"fvgs": len(fvgs), "order_blocks": len(obs), "shifts": len(shifts)}
