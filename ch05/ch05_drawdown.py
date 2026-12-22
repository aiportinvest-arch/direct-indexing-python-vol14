# 5장: 낙폭 두 가지(일간·주간)를 다시 재고, 고점·바닥·회복까지 걸린 기간과 시작 주 막대의 끝을 확인한다.
import os, sys, json
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";")); S = P["series"]
EP = json.load(open(C / "etf_prices.json", encoding="utf-8"))
SEL = json.load(open(C / "etf_selection.json", encoding="utf-8"))
code = {"KODEX 200": "069500"} | {x["name"]: x["code"] for x in SEL["chosen"]}

def daily(s):  # metrics() 와 같이 첫 수익률이 난 날부터 곱한다
    p = pd.Series(EP[code[s]]["px"]); p.index = pd.to_datetime(p.index); p = p.sort_index()
    r = p.loc[p.index[-1] - pd.DateOffset(years=5):].pct_change(fill_method=None).iloc[1:]
    return (1 + r.dropna()).cumprod()
def deep(c):  # 낙폭, 고점 날짜, 바닥 날짜
    dd = c / c.cummax() - 1; low = dd.idxmin(); return float(dd.min()), c.loc[:low].idxmax(), low

saved = {x["sym"]: x for x in P["etf5y"]}
print("일간    주간    고점 → 바닥(일간)   ETF")
err = 0.0
for s in ("KODEX 200", "TIGER 로우볼", "PLUS 고배당주", "TIME 코스피액티브", "MIDAS 코스피액티브", "KODEX 모멘텀주"):
    a, pk, lo = deep(daily(s)); w = pd.Series(S[s]["g"], index=S[s]["d"]); b, _, _ = deep(w)
    print(f"{a*100:5.1f}% {b*100:5.1f}%  {pk:%y-%m-%d} → {lo:%y-%m-%d}  {s}")
    err = max(err, abs(a - saved[s]["mdd"]), abs(b - min(S[s]["dd"])))
print(f"저장값(일간 mdd·주간 dd)과의 최대 차이: {err:.1e}")

print("\n[물속에 있던 기간] 고점을 되찾지 못한 가장 긴 두 구간(달력 일수)")
for s in ("KODEX 200", "TIGER 로우볼", "PLUS 고배당주"):
    c = daily(s); top = c.cummax(); runs = []; start = None
    for d, under in (c < top).items():
        if under and start is None: start = c.loc[:d].index[-2]  # 직전 고점 날짜
        if not under and start is not None: runs.append((start, d, "회복")); start = None
    if start is not None: runs.append((start, c.index[-1], "미회복"))
    for a, z, st in sorted(runs, key=lambda x: x[0] - x[1])[:2]:
        dep = float((c.loc[a:z] / c.loc[a] - 1).min())
        print(f"  {s:<9} {a:%y-%m-%d} ~ {z:%y-%m-%d} {(z-a).days:4d}일 {dep*100:6.1f}% {st}")

print("\n[시작 주 막대] 끝은 max = 점 수 − 27")
k = S["KODEX 200"]; last = len(k["g"]) - 27
def from_week(s, f):
    pk = m = 0.0
    for v in S[s]["g"][f:]: pk = max(pk, v); m = max(m, 1 - v / pk)
    return m
for f in (0, 104, 208, last, k["d"].index("2026-06-26"), k["d"].index("2026-08-07")):
    mark = "" if f <= last else "  (막대 밖)"
    print(f"  {f:3d} {k['d'][f]}  기준 {-from_week('KODEX 200', f)*100:.1f}%  로우볼 {-from_week('TIGER 로우볼', f)*100:.1f}%{mark}")
top = max(range(len(k["g"])), key=lambda i: k["g"][i])
print(f"  막대 끝 칸 {last}({k['d'][last]}), 주간 고점 칸 {top}({k['d'][top]})")
