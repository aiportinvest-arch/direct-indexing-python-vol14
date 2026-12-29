# Chapter 16: measure the size of look-ahead bias with real data. How good would it look if you had carried today's weights and constituents back five years?
import os, sys, re, json, math
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch16/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, D = load("src_kr/data4.js", "Q"), load("src_kr/data.js", "D")
PX, W, S = np.array(Q["px"]), np.array(Q["w"]), np.array(Q["spy"]); T = PX.shape[1]; G = PX[:, 1:] / PX[:, :-1]; yrs = (T - 1) / 52

def run(w, every=13):  # restore the target weights every quarter, zero cost
    w0 = w / w.sum(); w = w0.copy(); eq = 1.0
    for t in range(T - 1):
        if t % every == 0: w = w0.copy()
        r = w @ G[:, t]; eq *= r; w = w * G[:, t] / r
    return eq ** (1 / yrs) - 1
bm = S[-1] ** (1 / yrs) - 1; order = np.argsort(-W)
print(f"{Q['dates'][0]} to {Q['dates'][-1]}, {Q['n']} stocks, KODEX 200 {bm:.1%} a year")
print("\n annual  vs idx   what was carried back")
for name, w in (("today's weights, all 188 stocks", W), ("today's top 10 by weight", np.where(np.isin(np.arange(len(W)), order[:10]), W, 0)),
                ("188 stocks equal weight", np.ones(len(W))), ("today's top 10, equal weight", np.isin(np.arange(len(W)), order[:10]) * 1.0)):
    c = run(w); print(f"  {c:>6.1%} {(c - bm) * 100:>+8.1f}%p   {name}")

g = PX[:, -1]  # five-year total-return multiple
print("\nfive groups in order of today's weight (KODEX 200 is " + f"{S[-1]:.2f}x)\n  group    weight   median   stocks above KODEX")
for k, b in enumerate(np.array_split(order, 5), 1):
    print(f"  {k}  {len(b)} stocks  {W[b].sum() / W.sum():>6.1%}   {np.median(g[b]):.2f}x   {(g[b] > S[-1]).mean():>4.0%}")
back = W / g; back /= back.sum()  # assume share counts unchanged and roll weights back five years
print("\nrolling weights back five years (assumes fixed share counts)")
STK = {"삼성전자": "Samsung Electronics", "SK하이닉스": "SK Hynix", "KB금융": "KB Financial", "삼성전기": "Samsung Electro-Mechanics"}
for i in order[:4]: print(f"  {STK[Q['tick'][i]]}: today {W[i] / W.sum():.1%} ← 5 years ago {back[i]:.1%} ({g[i]:.1f}x in 5 years)")
print(f"  bought at these estimated weights and left alone: {((back @ g) ** (1 / yrs) - 1):.1%} a year ({((back @ g) ** (1 / yrs) - 1 - bm) * 100:+.1f}%p vs KODEX 200)")

print("\n2-year excess returns stored by screen 01 (values carrying a do-not-interpret tag)")
print("  " + "  ".join(f"N={b['N']} {b['excess_ann_pct']:+.1f}%p" for b in D["by_N"] if b["N"] in (10, 50, 100, D["n_received"])))
