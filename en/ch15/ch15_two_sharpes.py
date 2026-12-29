# Chapter 15: the Sharpe of the same KODEX 200 is 0.53 (table), 0.85 (builder), 1.30 (unbundling editor). Change the period and the definition one at a time to split the gap.
import os, sys, re, json, math
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch15/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, P = load("src_kr/data4.js", "Q"), load("src_kr/data2.js", "P")
k = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200"); RF = k["rf"]
S = np.array(Q["spy"]); r = S[1:] / S[:-1] - 1; T = len(S)
sh = lambda x, rf: (x.mean() * 52 - rf) / (x.std() * math.sqrt(52))
print(f"risk-free {RF:.2%} · Sharpe in the performance table (5 years, daily) {k['sharpe']:.2f}")
print("KODEX 200 Sharpe (with risk-free subtracted / not subtracted)")
for name, a in (("full 5 years weekly", 0), ("after 52 weeks (builder)", 52), ("last 104 weeks (unbundling editor)", T - 1 - 104)):
    print(f"  {sh(r[a:], RF):.2f} / {sh(r[a:], 0):.2f}  {name}, from {Q['dates'][a]}")
a, b, c = sh(r[52:], RF), sh(r[-104:], RF), sh(r[-104:], 0)
print(f"gap 0.85 → 1.30: {c - a:+.2f} = period {b - a:+.2f} + definition (risk-free not subtracted) {c - b:+.2f}")

# end values of the screener slider: the 2% and 98% positions of the sorted values
w = sorted(Q["w"]); n = len(w); lo, hi = w[math.floor(n * .02)], w[math.floor(n * .98)]
print(f"\n{n} index weights: min {w[0]:.2%} max {w[-1]:.2%}\n  slider ends {lo:.2%} to {hi:.2%}")
out = [(Q["tick"][i], f"{v:.2%}") for i, v in enumerate(Q["w"]) if v > hi]; low = [Q["tick"][i] for i, v in enumerate(Q["w"]) if v < lo]
STK = {"삼성전자": "Samsung Electronics", "SK하이닉스": "SK Hynix", "KB금융": "KB Financial"}
print("  stocks above the upper end:", ", ".join(f"{STK.get(n, n)} {v}" for n, v in out), "· below the lower end", len(low))
print(f"  just switching the condition on (both ends unchanged) keeps {sum(lo <= v <= hi for v in Q['w'])} of {n} stocks; weight dropped {sum(v for v in Q['w'] if not lo <= v <= hi):.1%}")
