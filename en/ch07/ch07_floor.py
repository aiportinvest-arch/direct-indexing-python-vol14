# Chapter 7: where does the 8.71% floor come from?
# The same 197 stocks are held under three weighting rules.
#  fixed weights: today's weights restored every day (the site's te())
#  fixed shares: the share counts that give today's weights, held from 2 years ago
#  start weights: bought on day one, 2 years ago, at today's weights and left alone
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch07/out/.")
          
    sys.exit(2)
import numpy as np, pandas as pd
ROOT = Path(os.environ["AIPORT_ROOT"])
CACHE = ROOT / "update" / "pipeline_kr" / "cache_kr"

def load(name):
    p = CACHE / name
    return json.loads(p.read_text(encoding="utf8"))

def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index)
    return s.sort_index().astype(float)

cons = load("constituents.json")["cons"]
px = load("prices.json")["px"]
bench = ser(load("etf_prices.json")["069500"]["px"])
stk = pd.DataFrame({c["code"]: ser(px[c["code"]])
                    for c in cons})
start = bench.index[-1] - pd.Timedelta(days=730)
two = stk.loc[stk.index >= start]
two = two.dropna(axis=1, thresh=int(len(two) * 0.95))
two = two.ffill().dropna(axis=1)
bm = bench.reindex(two.index).ffill().pct_change().iloc[1:]
rt = two.pct_change().iloc[1:]
w0 = pd.Series({c["code"]: c["w"] for c in cons})[list(two)]
wt = w0 / w0.sum()

def fixed_weight(w):
    return (rt[w.index] * w / w.sum()).sum(axis=1)

def hold(w, day):    # hold the shares that give weights w on day "day"
    p = two[w.index]
    v = (p * (w / p.iloc[day])).sum(axis=1)
    return v.pct_change().iloc[1:]

def fixed_shares(w): return hold(w, -1)       # anchored at the last day
def first_day(w): return hold(w, 0)           # anchored at the first day

def row(r, part=slice(None)):
    d = (r - bm).iloc[part]
    return d.std() * np.sqrt(252) * 100, d.mean() * 252 * 100

RULES = [("fixed weights", fixed_weight),
         ("fixed shares ", fixed_shares), ("start weights", first_day)]
print("rule            TE%  ann.gap%p  corr")
for label, f in RULES:
    r = f(wt); t, m = row(r)
    c = np.corrcoef(r, bm)[0, 1]
    print(f"{label}  {t:>7.2f} {m:>9.2f}  {c:.4f}")

print("\nTE% by N            fixed wgt  fixed shs")
for N in (10, 20, 50, 100, 150, len(wt)):
    w = wt.iloc[:N]
    a, b = row(fixed_weight(w))[0], row(fixed_shares(w))[0]
    print(f"  N={N:<4} wgt {w.sum() * 100:>5.1f}%",
          f"{a:>8.2f} {b:>9.2f}")

half = len(rt) // 2
print("\nsplit into halves             fixed wgt  fixed shs")
for label, part in (("first half ", slice(0, half)),
                    ("second half", slice(half, None))):
    d = rt.index[part]
    a = row(fixed_weight(wt), part)[0]
    b = row(fixed_shares(wt), part)[0]
    print(f"  {label} {d[0].date()}~{d[-1].date()}",
          f"{a:>8.2f} {b:>9.2f}")

val = two * (wt / two.iloc[-1])
hist = val.div(val.sum(axis=1), axis=0)
nm = {c["code"]: c["name"] for c in cons}
NAMES = {"삼성전자": "Samsung Electronics", "SK하이닉스": "SK Hynix",
         "SK스퀘어": "SK Square", "KB금융": "KB Financial"}
print("\nweights backed out with fixed shares%  first  middle  last(today)")
for c in wt.index[:4]:
    h = hist[c] * 100
    pad = " " * (26 - len(NAMES.get(nm[c], nm[c])))
    print(f"  {NAMES.get(nm[c], nm[c])}{pad}{h.iloc[0]:>4.1f}"
          f"{h.iloc[half]:>9.1f}{h.iloc[-1]:>10.1f}")

rf, rs = fixed_weight(wt), fixed_shares(wt)
big = (rs - bm).abs().nlargest(2).index
print("\ntwo largest days (fixed shares)  KODEX 200%  portfolio%  gap%p")
for d in sorted(big):
    x, y = bm[d] * 100, rs[d] * 100
    print(f"  {d.date()} {x:>22.2f} {y:>9.2f} {y - x:>7.2f}")
for label, r in (("fixed weights", rf), ("fixed shares", rs)):
    v = (r - bm).drop(big).std() * np.sqrt(252) * 100
    print(f"  without those two days, {label} {v:.2f}%")
