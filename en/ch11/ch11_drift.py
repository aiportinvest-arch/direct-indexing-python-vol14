# Chapter 11: measure the screen's assumption of '5% traded at each rebalance' with two years of real prices.
# Buy the top 50 stocks at day-one target weights and count the share (one side) needed to return to target at each interval.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch11/out/."); sys.exit(2)
C = Path(os.environ["AIPORT_ROOT"]) / "update" / "pipeline_kr" / "cache_kr"
load = lambda n: json.loads((C / n).read_text(encoding="utf-8"))
cons = load("constituents.json")["cons"]; PX = load("prices.json")["px"]
end = pd.Timestamp(max(load("etf_prices.json")["069500"]["px"]))

def ser(d):
    s = pd.Series(d, dtype=float); s.index = pd.to_datetime(s.index); return s.sort_index()

px = pd.DataFrame({c["code"]: ser(PX[c["code"]]) for c in cons if c["code"] in PX})
px = px.loc[px.index >= end - pd.Timedelta(days=730)]
px = px.dropna(axis=1, thresh=int(len(px) * 0.95)).ffill().dropna(axis=1).iloc[:, :50]
w = pd.Series({c["code"]: c["w"] for c in cons})[px.columns]; cap = (w / w.sum()).to_numpy(); eq = np.full(50, 1 / 50)
r = px.pct_change().fillna(0).to_numpy(); years = (len(px) - 1) / 252

def run(target, freq, band=0.0):
    """freq: interval for resetting. band: skip if half the sum of weight gaps is below it."""
    per = px.index.to_period(freq); last = np.r_[per[1:] != per[:-1], False]  # last trading day of each period (end date excluded)
    v = target.copy(); once = []; sold = 0.0; cost = 0.0
    for i in range(len(px)):
        v = v * (1 + r[i])
        if last[i]:
            tot = v.sum(); t = np.abs(v / tot - target).sum() / 2  # one-side (sell) share traded
            if t > band: once.append(t); sold += t; cost += t * (2 * 5e-4 + 0.002); v = target * tot
    return once, sold / years, cost / years

print(f"top 50 stocks, {px.index[0].date()}~{px.index[-1].date()} ({years:.2f} years)")
print("cost = trading 5bp x2 + 0.20% tax on sales")
print(f"\n{'target':<12}{'freq':<9}{'n':>3}{'med.':>7}{'max':>7}{'turn':>7}{'cost':>8}")
for nm, tg in (("today's wts", cap), ('equal wts', eq)):
    for f, lab in (("M", 'monthly'), ("Q", 'quarterly'), ("Y", 'yearly')):
        o, turn, c = run(tg, f)
        print(f"{nm:<12}{lab:<9}{len(o):>3}{np.median(o)*100:>6.1f}%{max(o)*100:>6.1f}%{turn*100:>6.1f}%{c*100:>7.3f}%")
print("\ncheck monthly, reset only if the gap exceeds the band (equal weights)")
for b in (0.0, 0.05, 0.10):
    o, turn, c = run(eq, "M", b); print(f"  band {b*100:>4.0f}%: {len(o):>2} times, turnover {turn*100:>5.1f}%, cost {c*100:.3f}%")
print(f"\nscreen assumption (quarterly, 5%): turnover {0.05*4*100:.1f}%, cost {0.05*4*(2*5e-4+0.002)*100:.3f}%")
