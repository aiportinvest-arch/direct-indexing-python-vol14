# 7장: 바닥값 8.71%는 어디서 오나.
# 같은 197종목을 세 가지 비중 규칙으로 담아 본다.
#  고정 비중: 오늘 비중을 매일 다시 맞춘다 (사이트의 te())
#  고정 주수: 오늘 비중이 되는 주식 수를 2년 전부터 둔다
#  처음 비중: 2년 전 첫날에 오늘 비중으로 사서 그대로 둔다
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

def hold(w, day):    # day 날의 비중이 w 가 되는 주식 수로 보유
    p = two[w.index]
    v = (p * (w / p.iloc[day])).sum(axis=1)
    return v.pct_change().iloc[1:]

def fixed_shares(w): return hold(w, -1)       # 끝날 기준
def first_day(w): return hold(w, 0)           # 첫날 기준

def row(r, part=slice(None)):
    d = (r - bm).iloc[part]
    return d.std() * np.sqrt(252) * 100, d.mean() * 252 * 100

RULES = [("고정 비중", fixed_weight),
         ("고정 주수", fixed_shares), ("처음 비중", first_day)]
print("규칙      추적오차%  연차이%p  상관")
for label, f in RULES:
    r = f(wt); t, m = row(r)
    c = np.corrcoef(r, bm)[0, 1]
    print(f"{label}  {t:>7.2f} {m:>9.2f}  {c:.4f}")

print("\nN별 추적 오차%      고정 비중  고정 주수")
for N in (10, 20, 50, 100, 150, len(wt)):
    w = wt.iloc[:N]
    a, b = row(fixed_weight(w))[0], row(fixed_shares(w))[0]
    print(f"  N={N:<4} 비중 {w.sum() * 100:>5.1f}%",
          f"{a:>8.2f} {b:>9.2f}")

half = len(rt) // 2
print("\n기간을 반으로 나누면            고정 비중  고정 주수")
for label, part in (("앞 절반", slice(0, half)),
                    ("뒤 절반", slice(half, None))):
    d = rt.index[part]
    a = row(fixed_weight(wt), part)[0]
    b = row(fixed_shares(wt), part)[0]
    print(f"  {label} {d[0].date()}~{d[-1].date()}",
          f"{a:>8.2f} {b:>9.2f}")

val = two * (wt / two.iloc[-1])
hist = val.div(val.sum(axis=1), axis=0)
nm = {c["code"]: c["name"] for c in cons}
print("\n고정 주수로 되짚은 비중%  첫날  가운데날  끝날(오늘)")
for c in wt.index[:4]:
    h = hist[c] * 100
    pad = " " * (26 - len(nm[c].encode("cp949")))
    print(f"  {nm[c]}{pad}{h.iloc[0]:>4.1f}"
          f"{h.iloc[half]:>9.1f}{h.iloc[-1]:>10.1f}")

rf, rs = fixed_weight(wt), fixed_shares(wt)
big = (rs - bm).abs().nlargest(2).index
print("\n고정 주수의 가장 큰 이틀  KODEX 200%  내 묶음%  차이%p")
for d in sorted(big):
    x, y = bm[d] * 100, rs[d] * 100
    print(f"  {d.date()} {x:>22.2f} {y:>9.2f} {y - x:>7.2f}")
for label, r in (("고정 비중", rf), ("고정 주수", rs)):
    v = (r - bm).drop(big).std() * np.sqrt(252) * 100
    print(f"  이틀을 빼면 {label} {v:.2f}%")
