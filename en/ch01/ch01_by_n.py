# Chapter 1: check the first number on the number-of-stocks screen (annual tracking error 10.00% at 50) two ways.
# (1) Read the by_N table in the site data file src_kr/data.js. (2) Recompute the same table from the price and
# constituent data in cache_kr with the formula of build_data_kr.py:27-34 and compare (the batch is not imported).
import os, sys, json, math
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch01/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load_js(p):  # read a data file of the form 'const D={...};' as JSON
    s = p.read_text(encoding="utf-8"); s = s[s.index("=") + 1:].rstrip().rstrip(";")
    return json.loads(s.replace("NaN", "null"))

D = load_js(ROOT / "src_kr" / "data.js")
BN = D["by_N"]
print(f"data as of {D['asof']}, 2-year window {D['period'][0]} ~ {D['period'][1]}, stocks in calculation {D['n_received']}")
aFit = sum(b["te_ann_pct"] * math.sqrt(b["N"]) for b in BN) / len(BN)   # index.html line 163
print(f"{'N':>4} {'ann. TE':>10} {'weight':>8} {'corr':>7} {'a/√N':>7}")
for b in BN:
    print(f"{b['N']:>4} {b['te_ann_pct']:>9.3f}% {b['cum_w'] * 100:>7.1f}% {b['corr']:>7.4f} {aFit / math.sqrt(b['N']):>6.2f}%")
print(f"a = {aFit:.3f}, slider start value=3 → N={BN[3]['N']}, floor (last N) {BN[-1]['te_ann_pct']}%")

# ---- recompute: same formula as build_data_kr.py:27-34 on the constituents and prices in cache_kr ----
C = ROOT / "update" / "pipeline_kr" / "cache_kr"
CONS = json.load(open(C / "constituents.json", encoding="utf-8"))
PR = json.load(open(C / "prices.json", encoding="utf-8"))
EP = json.load(open(C / "etf_prices.json", encoding="utf-8"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
cons = CONS["cons"]
w0 = pd.Series({c["code"]: c["w"] for c in cons})
stk = pd.DataFrame({c["code"]: ser(PR["px"][c["code"]]) for c in cons if c["code"] in PR["px"]})
bm_px = ser(EP["069500"]["px"]); end = bm_px.index[-1]
two = stk.loc[stk.index >= end - pd.Timedelta(days=730)]
print(f"\nconstituents {len(cons)}, with prices {stk.shape[1]}, trading days in the 2-year window {len(two)}")
two = two.dropna(axis=1, thresh=int(len(two) * 0.95)).ffill().dropna(axis=1)
print(f"stocks with at least 95% of prices {two.shape[1]} (dropped {stk.shape[1] - two.shape[1]})")
rt = two.pct_change().iloc[1:]; bm = bm_px.reindex(two.index).ffill().pct_change().iloc[1:]
tk = [c["code"] for c in cons if c["code"] in rt.columns]; wt = w0[tk] / w0[tk].sum()
def te(wv):
    wv = wv / wv.sum(); r = (rt[wv.index] * wv).sum(axis=1); return float((r - bm).std() * np.sqrt(252))
worst = 0.0
for b in BN:
    v = round(te(wt.iloc[:b["N"]]) * 100, 3); worst = max(worst, abs(v - b["te_ann_pct"]))
    print(f"  N={b['N']:>3}  recomputed {v:>7.3f}%  stored {b['te_ann_pct']:>7.3f}%  {'same' if v == b['te_ann_pct'] else 'differs'}")
print(f"largest difference {worst:.3f}%p")
print(f"sum of today's weights (original weights of the 197 stocks) {w0[tk].sum():.4f}, weight of dropped stocks {1 - w0[tk].sum():.4f}")
