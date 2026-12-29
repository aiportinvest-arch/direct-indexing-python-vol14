# Chapter 2: recompute the table of the replication screen (P.repl) from price and constituent data (same formula as build_data_kr.py:87-97).
# Also look at four values the screen does not show: fit-period error, stocks actually held, nonzero optimizer weights, full replication over the test period.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import nnls

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch02/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
read = lambda p: json.loads(p.read_text(encoding="utf-8"))
def load_js(p):
    s = p.read_text(encoding="utf-8"); return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";").replace("NaN", "null"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)

cons, PX, EP = read(C / "constituents.json")["cons"], read(C / "prices.json")["px"], read(C / "etf_prices.json")
w0 = pd.Series({c["code"]: c["w"] for c in cons})
stk = pd.DataFrame({c["code"]: ser(PX[c["code"]]) for c in cons if c["code"] in PX})
bp = ser(EP["069500"]["px"]); end = bp.index[-1]
two = stk.loc[stk.index >= end - pd.Timedelta(days=730)]
two = two.dropna(axis=1, thresh=int(len(two) * 0.95)).ffill().dropna(axis=1)
rt = two.pct_change().iloc[1:]; bm = bp.reindex(two.index).ffill().pct_change().iloc[1:]
tk = [c["code"] for c in cons if c["code"] in rt.columns]; wt = w0[tk] / w0[tk].sum()
sec = pd.Series({c["code"]: c["sector"] for c in cons})[tk]
mid = len(rt) // 2; FIT, TEST = slice(0, mid), slice(mid, None)
print(f"returns {len(rt)} days = fit {mid} days + test {len(rt) - mid} days (from {rt.index[mid].date()})")

def te(w, part):
    w = w / w.sum(); d = (rt[w.index].iloc[part] * w).sum(axis=1) - bm.iloc[part]
    return float(d.std() * np.sqrt(252) * 100)
def strat(N):
    out = {}
    for s, sw in wt.groupby(sec).sum().items():
        m = wt[sec == s].sort_values(ascending=False).iloc[:max(1, int(round(N * sw)))]
        for t, v in (m / m.sum() * sw).items(): out[t] = v
    return pd.Series(out)
def fit_nnls(names):
    return pd.Series(nnls(rt[names].iloc[FIT].values, bm.iloc[FIT].values)[0], index=names)
full = fit_nnls(tk)
print(f"step 1 NNLS (197 stocks): weights above 0: {(full > 1e-9).sum()}, sum of weights {full.sum():.3f}\n")

saved = {r["N"]: r for r in load_js(ROOT / "src_kr" / "data2.js")["repl"]}
print(f"{'N':>4} {'method':<10}{'fit':>8}{'test':>8}{'stored':>8}{'held':>6}")
for N in (20, 50, 100, 150):
    opt = fit_nnls(full.nlargest(N).index)
    for key, name, w in (("top", "Top N", wt.iloc[:N]), ("strat", "Stratified", strat(N)), ("opt", "Optimized", opt)):
        t = round(te(w, TEST), 2)
        print(f"{N:>4} {name:<10}{te(w, FIT):>7.2f}%{t:>7.2f}%{saved[N][key]:>8}{(w > 1e-9).sum():>6}  {'same' if t == saved[N][key] else 'differs'}")
print(f"\nfull replication (197 stocks, today's weights): fit {te(wt, FIT):.2f}%, test {te(wt, TEST):.2f}%, whole 2 years {te(wt, slice(None)):.3f}%")
o = fit_nnls(full.nlargest(50).index); o = o / o.sum()
print("sum of the top two stocks' weights: today %.1f%%, optimized (N=50) %.1f%%" % (wt.iloc[:2].sum() * 100, o[wt.index[:2]].sum() * 100))
