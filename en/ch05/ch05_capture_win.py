# Chapter 5: recompute up/down capture and the 1-year rolling win rate from raw prices, and change the measuring interval.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch05/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";")); saved = {x["sym"]: x for x in P["etf5y"]}
EP = json.load(open(C / "etf_prices.json", encoding="utf-8"))
SEL = json.load(open(C / "etf_selection.json", encoding="utf-8"))
name = {"069500": "KODEX 200"} | {x["code"]: x["name"] for x in SEL["chosen"]}
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
px = pd.DataFrame({n: ser(EP[c]["px"]) for c, n in name.items()}).dropna(subset=["KODEX 200"])
R = px.pct_change(fill_method=None).loc[px.index[-1] - pd.DateOffset(years=5):].iloc[1:]
B = "KODEX 200"

def capture(r, b): return r[b > 0].mean() / b[b > 0].mean(), r[b < 0].mean() / b[b < 0].mean()
def monthly(s):
    r = R[s].dropna(); f = lambda x: (1 + x).resample("ME").prod() - 1
    return f(r), f(R[B].reindex(r.index))
def win(s, n=252):
    r = R[s].dropna(); b = R[B].reindex(r.index); f = lambda x: (1 + x).rolling(n).apply(np.prod, raw=True)
    d = (f(r) - f(b)).dropna(); return float((d > 0).mean()), len(d)

mb = monthly(B)[1]
print(f"months {len(mb)}: up months {(mb > 0).sum()}, down months {(mb < 0).sum()}")
print(f"the first month has {int((R.index < '2021-12-01').sum())} trading days from {R.index[0].date()}, the last month runs to {R.index[-1].date()}")
print("\nmonthly up down / daily up down / win rate  ETF")
err = 0.0
for s in px.columns[1:]:
    u, d = capture(*monthly(s)); r = R[s].dropna(); u1, d1 = capture(r, R[B].reindex(r.index)); w, nw = win(s)
    err = max(err, abs(u - saved[s]["up"]), abs(d - saved[s]["down"]), abs(w - saved[s]["win"]))
    print(f"{u*100:4.0f}% {d*100:4.0f}% / {u1*100:4.0f}% {d1*100:4.0f}% / {w*100:3.0f}%  {s}")
print(f"largest difference from stored values (up, down, win rate): {err:.1e}")

print("\n[Ratios near 1] up > 1 and down < 1")
for s in px.columns[1:]:
    u, d = saved[s]["up"], saved[s]["down"]
    if u > 1 and d < 1: print(f"  up {u:.4f} down {d:.4f}  {s}")

print("\n[Weight of one month] drop the largest months one at a time (low vol)")
r, b = monthly("TIGER 로우볼")
print(f"  all months        up {capture(r, b)[0]*100:.0f}% down {capture(r, b)[1]*100:.0f}%")
for lab, m in (("up month", b.idxmax()), ("down month", b.idxmin())):
    u, d = capture(r.drop(m), b.drop(m))
    print(f"  without {m:%Y-%m} ({lab} {b[m]*100:+.1f}%) → up {u*100:.0f}% down {d*100:.0f}%")

print("\n[Window length] win rate 126 / 252 / 504 days (number of 252-day windows)")
for s in ("TIGER 200", "TIGER 로우볼", "PLUS 고배당주", "RISE ESG사회책임투자"):
    print("  " + " / ".join(f"{win(s, n)[0]*100:.0f}%" for n in (126, 252, 504)) + f"  ({win(s)[1]})  {s}")
hi = sum(x["win"] >= .6 for x in saved.values() if x["sym"] != B); lo = sum(x["win"] <= .4 for x in saved.values() if x["sym"] != B)
print(f"\nwin rate 60% or more: {hi}, 40% or less: {lo}, between 40 and 60%: {16 - hi - lo}")
