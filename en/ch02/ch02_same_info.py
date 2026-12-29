# Chapter 2: what happens if all three methods get information only up to the same date.
# On screen, top N and stratified use the weights of the day the test ended (today); the optimizer uses only returns before the test.
# Here the weights just before the test are estimated backwards (share counts assumed unchanged: today's weight / today's price x that day's price),
# given equally to all three, and measured with daily reset and with buy-and-hold. A check approximation, not a standard result.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import nnls

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch02/out/."); sys.exit(2)
C = Path(os.environ["AIPORT_ROOT"]) / "update" / "pipeline_kr" / "cache_kr"
read = lambda f: json.loads((C / f).read_text(encoding="utf-8"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
cons, PX = read("constituents.json")["cons"], read("prices.json")["px"]; bp = ser(read("etf_prices.json")["069500"]["px"])
stk = pd.DataFrame({c["code"]: ser(PX[c["code"]]) for c in cons if c["code"] in PX})
two = stk.loc[stk.index >= bp.index[-1] - pd.Timedelta(days=730)]
two = two.dropna(axis=1, thresh=int(len(two) * 0.95)).ffill().dropna(axis=1)
rt = two.pct_change().iloc[1:]; bm = bp.reindex(two.index).ffill().pct_change().iloc[1:]; mid = len(rt) // 2
tk = [c["code"] for c in cons if c["code"] in rt.columns]
w0 = pd.Series({c["code"]: c["w"] for c in cons})[tk]; today = w0 / w0.sum()
sec = pd.Series({c["code"]: c["sector"] for c in cons})[tk]

def weights_at(i):  # estimated weights on day i (share counts fixed)
    v = today / two[tk].iloc[-1] * two[tk].iloc[i]; return (v / v.sum()).sort_values(ascending=False)
past = weights_at(mid)  # row mid of two = last day of the fit window
for name, i in (("2 years ago", 0), ("just before test", mid), ("today", -1)):
    w = weights_at(i); print(f"{two.index[i].date()} {name}: top two {w.iloc[:2].sum() * 100:.1f}%, IT {w.groupby(sec).sum()['정보기술'] * 100:.1f}%")

def top(W, N): return W.sort_values(ascending=False).iloc[:N]
def strat(W, N):
    out = {}
    for s, sw in W.groupby(sec).sum().items():
        m = W[sec == s].sort_values(ascending=False).iloc[:max(1, int(round(N * sw)))]
        for t, v in (m / m.sum() * sw).items(): out[t] = v
    return pd.Series(out)
def fit(names): return pd.Series(nnls(rt[names].iloc[:mid].values, bm.iloc[:mid].values)[0], index=names)
full = fit(tk)
def reset(w):  # reset to the same weights every day (same assumption as the screen's te)
    w = w / w.sum(); r = (rt[w.index].iloc[mid:] * w).sum(axis=1); return float((r - bm.iloc[mid:]).std() * np.sqrt(252) * 100)
def hold(w):  # buy once just before the test and hold
    w = w / w.sum(); P = two[w.index].iloc[mid:]; r = (P / P.iloc[0] * w).sum(axis=1).pct_change().iloc[1:]
    return float((r - bm.iloc[mid:]).std() * np.sqrt(252) * 100)

G = {"(1) screen: today's weights, daily reset": (lambda N: today.iloc[:N], lambda N: strat(today, N), reset, today),
     "(2) pre-test weights, daily reset": (lambda N: top(past, N), lambda N: strat(past, N), reset, past),
     "(3) pre-test weights, buy and hold": (lambda N: top(past, N), lambda N: strat(past, N), hold, past)}
print("\nannual tracking error in the test period (%)")
for name, (f_top, f_strat, how, whole) in G.items():
    print(f"{name}  (full replication, 197 stocks {how(whole):.2f})")
    for N in (20, 50, 100, 150):
        o = fit(full.nlargest(N).index)
        print(f"  N={N:<4} top N {how(f_top(N)):>6.2f}   stratified {how(f_strat(N)):>6.2f}   optimized {how(o):>6.2f}")
big = bm.iloc[mid:].abs().nlargest(3)
print("\nthree days with the largest daily move of KODEX 200 in the test period\n ", ", ".join(f"{d.date()} {bm[d] * 100:+.1f}%" for d in big.index))
