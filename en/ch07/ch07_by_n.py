# Chapter 7: recompute the ten tracking errors by number of stocks N from stored prices,
# match them with the site data, and split the part above the floor in two ways.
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

# 1) data: constituents and weights, stock prices, benchmark ETF (KODEX 200) prices
cons = load("constituents.json")["cons"]
px = load("prices.json")["px"]
bench = ser(load("etf_prices.json")["069500"]["px"])
stk = pd.DataFrame({c["code"]: ser(px[c["code"]])
                    for c in cons if c["code"] in px})
name = {c["code"]: c["name"] for c in cons}
w0 = pd.Series({c["code"]: c["w"] for c in cons})

# 2) only stocks with at least 95% of prices in the last 730 days
start = bench.index[-1] - pd.Timedelta(days=730)
two = stk.loc[stk.index >= start]
need = int(len(two) * 0.95)
drop = [c for c in two if two[c].count() < need]
two = two.dropna(axis=1, thresh=need).ffill().dropna(axis=1)
print(f"{len(cons)} constituents → 2-year prices {two.shape[1]} stocks",
      f"(trading days {len(two)}, minimum {need} days)")
for c in drop:
    NAMES = {"LG씨엔에스": "LG CNS", "달바글로벌": "Dalba Global"}
    print(f"  dropped: {NAMES.get(name[c], name[c])}, {stk[c].count()} days of prices,",
          f"weight {w0[c] * 100:.3f}%")

rt = two.pct_change().iloc[1:]
bm = bench.reindex(two.index).ffill().pct_change().iloc[1:]
tick = [c["code"] for c in cons if c["code"] in rt]
wt = w0[tick] / w0[tick].sum()

def te(w):
    w = w / w.sum()
    d = (rt[w.index] * w).sum(axis=1) - bm
    return float(d.std() * np.sqrt(252)) * 100

# 3) compare with the site data
text = (ROOT / "src_kr" / "data.js").read_text(encoding="utf8")
text = text[text.index("=") + 1:].rstrip().rstrip(";")
D = json.loads(text)
a = np.mean([b["te_ann_pct"] * np.sqrt(b["N"])
             for b in D["by_N"]])
floor = D["by_N"][-1]["te_ann_pct"]
print(f"period {rt.index[0].date()} ~ {rt.index[-1].date()},",
      f"a = {a:.2f}, floor = {floor}")
print("  N  wgt%    recomp.  stored  a/√N  minus  sq.minus")
gap = 0
for b in D["by_N"]:
    N, v = b["N"], te(wt.iloc[:b["N"]])
    gap = max(gap, abs(v - b["te_ann_pct"]))
    q = np.sqrt(max(0, v * v - floor * floor))
    print(f"{N:>3} {b['cum_w'] * 100:>6.1f} {v:>8.3f}",
          f"{b['te_ann_pct']:>8.3f} {a / np.sqrt(N):>6.2f}",
          f"{v - floor:>5.2f} {q:>6.2f}")
print(f"largest difference between recomputed and stored {gap:.4f}%p")
# 4) first N where a/√N drops below the computed value, and the N where it meets the floor
low = next(b["N"] for b in D["by_N"]
           if a / np.sqrt(b["N"]) < b["te_ann_pct"])
print(f"first section where a/√N < computed: N = {low}")
print(f"N where a/√N equals the floor = {(a / floor) ** 2:.0f}")
NAMES2 = {"삼성전자": "Samsung Electronics", "SK하이닉스": "SK Hynix"}
print(f"{NAMES2[name[tick[0]]]} + {NAMES2[name[tick[1]]]} weight",
      f"{wt.iloc[:2].sum() * 100:.1f}%, effective number of stocks",
      f"1/Σw² = {1 / (wt ** 2).sum():.1f}")
