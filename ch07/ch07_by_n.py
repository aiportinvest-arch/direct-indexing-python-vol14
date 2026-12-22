# 7장: 종목 수 N별 추적 오차 10점을 저장된 가격에서 다시 구해
# 사이트 자료와 맞추고, 바닥값을 뺀 몫을 두 방법으로 나눈다.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면",
          "ch07/out/ 의 출력 파일을 읽으면 된다.")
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

# 1) 자료: 구성 종목·비중, 종목 가격, 기준 ETF(KODEX 200) 가격
cons = load("constituents.json")["cons"]
px = load("prices.json")["px"]
bench = ser(load("etf_prices.json")["069500"]["px"])
stk = pd.DataFrame({c["code"]: ser(px[c["code"]])
                    for c in cons if c["code"] in px})
name = {c["code"]: c["name"] for c in cons}
w0 = pd.Series({c["code"]: c["w"] for c in cons})

# 2) 최근 730일에서 가격이 95% 이상 있는 종목만
start = bench.index[-1] - pd.Timedelta(days=730)
two = stk.loc[stk.index >= start]
need = int(len(two) * 0.95)
drop = [c for c in two if two[c].count() < need]
two = two.dropna(axis=1, thresh=need).ffill().dropna(axis=1)
print(f"구성 {len(cons)}종목 → 2년 가격 {two.shape[1]}종목",
      f"(거래일 {len(two)}, 하한 {need}일)")
for c in drop:
    print(f"  빠진 종목: {name[c]} 가격 {stk[c].count()}일,",
          f"비중 {w0[c] * 100:.3f}%")

rt = two.pct_change().iloc[1:]
bm = bench.reindex(two.index).ffill().pct_change().iloc[1:]
tick = [c["code"] for c in cons if c["code"] in rt]
wt = w0[tick] / w0[tick].sum()

def te(w):
    w = w / w.sum()
    d = (rt[w.index] * w).sum(axis=1) - bm
    return float(d.std() * np.sqrt(252)) * 100

# 3) 사이트 자료와 대조
text = (ROOT / "src_kr" / "data.js").read_text(encoding="utf8")
text = text[text.index("=") + 1:].rstrip().rstrip(";")
D = json.loads(text)
a = np.mean([b["te_ann_pct"] * np.sqrt(b["N"])
             for b in D["by_N"]])
floor = D["by_N"][-1]["te_ann_pct"]
print(f"기간 {rt.index[0].date()} ~ {rt.index[-1].date()},",
      f"a = {a:.2f}, 바닥값 = {floor}")
print("  N  비중%  다시계산  저장값  a/√N  빼기  제곱빼기")
gap = 0
for b in D["by_N"]:
    N, v = b["N"], te(wt.iloc[:b["N"]])
    gap = max(gap, abs(v - b["te_ann_pct"]))
    q = np.sqrt(max(0, v * v - floor * floor))
    print(f"{N:>3} {b['cum_w'] * 100:>6.1f} {v:>8.3f}",
          f"{b['te_ann_pct']:>8.3f} {a / np.sqrt(N):>6.2f}",
          f"{v - floor:>5.2f} {q:>6.2f}")
print(f"다시 계산과 저장값의 최대 차이 {gap:.4f}%p")
# 4) a/√N 이 계산값 아래로 내려가는 첫 N, 바닥에 닿는 N
low = next(b["N"] for b in D["by_N"]
           if a / np.sqrt(b["N"]) < b["te_ann_pct"])
print(f"a/√N < 계산값이 되는 첫 구간 N = {low}")
print(f"a/√N = 바닥값이 되는 N = {(a / floor) ** 2:.0f}")
print(f"{name[tick[0]]}·{name[tick[1]]} 비중 합",
      f"{wt.iloc[:2].sum() * 100:.1f}%, 유효 종목 수",
      f"1/Σw² = {1 / (wt ** 2).sum():.1f}")
