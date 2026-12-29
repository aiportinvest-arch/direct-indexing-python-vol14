# Chapter 15: the more often you change the rule, the better 'the best one' gets on its own. Measure it with 100 real random runs and the 11 sector results.
import os, sys, re, json, math, random
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch15/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, P = load("src_kr/data4.js", "Q"), load("src_kr/data2.js", "P")
RF = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200")["rf"]
PX, SPY, SEC = np.array(Q["px"]), np.array(Q["spy"]), np.array(Q["sector"]); T = len(Q["dates"]); G = PX[:, 1:] / PX[:, :-1] - 1
sharpe = lambda r: (r.mean() * 52 - RF) / (r.std() * math.sqrt(52))

def bt(idx, n, seed=None):  # a trimmed bt of ch15_bt_rebuild (Sharpe only; cost does not enter the Sharpe)
    w = np.zeros(len(SEC)); R = []
    for t in range(52, T - 1):
        if (t - 52) % 13 == 0:
            if seed is None: v = {i: PX[i, t] / PX[i, t - 26] for i in idx}
            else: v = {i: (math.sin(seed * 12.9898 + i * 78.233 + t * 37.719) * 43758.5453) % 1 for i in idx}
            pick = sorted(idx, key=lambda i: -v[i])[:n]; w = np.zeros(len(SEC)); w[pick] = 1 / len(pick)
        r = w @ G[:, t]; R.append(r); w = w * (1 + G[:, t]) / (1 + r)
    return sharpe(np.array(R))

base = sharpe(SPY[53:] / SPY[52:-1] - 1); allidx = list(range(len(SEC)))
print(f"KODEX 200 Sharpe {base:.2f} (after the first 52 weeks)\n\n11 sectors, same rule (top 10 by 6-month momentum, quarterly)")
SECN = {"정보기술": "Info. Technology", "금융": "Financials", "경기소비재": "Cons. Discretionary", "헬스케어": "Health Care", "산업재": "Industrials", "소재": "Materials", "에너지": "Energy", "필수소비재": "Cons. Staples", "통신서비스": "Communication", "기타": "Other", "유틸리티": "Utilities"}
print("sector                stocks    held  rule Sharpe  all-stock Sharpe")
beat = 0
for s in dict.fromkeys(Q["sector"]):
    idx = [i for i in allidx if SEC[i] == s]; a, b = bt(idx, 10), bt(idx, 999); beat += a > base
    print(f"{SECN[s]:22} {len(idx):>6} {min(10, len(idx)):>8} {a:>10.2f} {b:>12.2f}")
print(f"sectors above KODEX 200: {beat} of 11")

it = [i for i in allidx if SEC[i] == "정보기술"]  # Information Technology
for name, idx in (("18 information-technology stocks", it), ("all 188 stocks", allidx)):
    s = np.array([bt(idx, 10, k) for k in range(1, 101)]); rng = random.Random(0)
    best = {k: np.mean([max(rng.sample(list(s), k)) for _ in range(4000)]) for k in (1, 5, 11, 20, 50)}
    print(f"\nrandom 10 × 100 runs from {name}\n  mean {s.mean():.2f}, best {s.max():.2f}, runs above KODEX 200 {(s > base).sum()}")
    print("  mean Sharpe when you try k times and keep only the best\n   ", "  ".join(f"k={k} {v:.2f}" for k, v in best.items()))
print("\nchance that at least one of k tries lands in the top 5%: 1-0.95^k\n ", "  ".join(f"k={k} {1 - .95 ** k:.0%}" for k in (1, 5, 11, 20, 50)))
