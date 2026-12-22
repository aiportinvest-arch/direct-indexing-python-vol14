# 5장: 상·하방 포획과 1년 롤링 승률을 가격 원자료에서 다시 계산하고, 재는 간격을 바꿔 본다.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch05/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";")); saved = {x["sym"]: x for x in P["etf5y"]}
EP = json.load(open(C / "etf_prices.json", encoding="utf-8"))
SEL = json.load(open(C / "etf_selection.json", encoding="utf-8"))
name = {"069500": "KODEX 200"} | {x["code"]: x["name"] for x in SEL["chosen"]}
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
px = pd.DataFrame({n: ser(EP[c]["px"]) for c, n in name.items()}).dropna(subset=["KODEX 200"])
R = px.pct_change(fill_method=None).loc[px.index[-1] - pd.DateOffset(years=5):].iloc[1:]
B = "KODEX 200"

def capture(r, b): return r[b > 0].mean() / b[b > 0].mean(), r[b < 0].mean() / b[b < 0].mean()
def monthly(s):
    r = R[s].dropna(); f = lambda x: (1 + x).resample("ME").prod() - 1
    return f(r), f(R[B].reindex(r.index))
def win(s, n=252):
    r = R[s].dropna(); b = R[B].reindex(r.index); f = lambda x: (1 + x).rolling(n).apply(np.prod, raw=True)
    d = (f(r) - f(b)).dropna(); return float((d > 0).mean()), len(d)

mb = monthly(B)[1]
print(f"달 {len(mb)}개: 오른 달 {(mb > 0).sum()}, 내린 달 {(mb < 0).sum()}")
print(f"첫 달 {R.index[0].date()}부터 {int((R.index < '2021-12-01').sum())}거래일, 끝 달은 {R.index[-1].date()}까지")
print("\n월간 상방 하방 / 일간 상방 하방 / 승률  ETF")
err = 0.0
for s in px.columns[1:]:
    u, d = capture(*monthly(s)); r = R[s].dropna(); u1, d1 = capture(r, R[B].reindex(r.index)); w, nw = win(s)
    err = max(err, abs(u - saved[s]["up"]), abs(d - saved[s]["down"]), abs(w - saved[s]["win"]))
    print(f"{u*100:4.0f}% {d*100:4.0f}% / {u1*100:4.0f}% {d1*100:4.0f}% / {w*100:3.0f}%  {s}")
print(f"저장값과의 최대 차이(상방·하방·승률): {err:.1e}")

print("\n[1 근처의 비율] 상방 > 1 이고 하방 < 1")
for s in px.columns[1:]:
    u, d = saved[s]["up"], saved[s]["down"]
    if u > 1 and d < 1: print(f"  상방 {u:.4f} 하방 {d:.4f}  {s}")

print("\n[한 달의 힘] 가장 크게 움직인 달을 하나씩 빼면(로우볼)")
r, b = monthly("TIGER 로우볼")
print(f"  전체          상방 {capture(r, b)[0]*100:.0f}% 하방 {capture(r, b)[1]*100:.0f}%")
for lab, m in (("오른 달", b.idxmax()), ("내린 달", b.idxmin())):
    u, d = capture(r.drop(m), b.drop(m))
    print(f"  {m:%Y-%m}({lab} {b[m]*100:+.1f}%) 제외 → 상방 {u*100:.0f}% 하방 {d*100:.0f}%")

print("\n[창 길이] 승률 126일 / 252일 / 504일 (252일 창의 수)")
for s in ("TIGER 200", "TIGER 로우볼", "PLUS 고배당주", "RISE ESG사회책임투자"):
    print("  " + " / ".join(f"{win(s, n)[0]*100:.0f}%" for n in (126, 252, 504)) + f"  ({win(s)[1]}개)  {s}")
hi = sum(x["win"] >= .6 for x in saved.values() if x["sym"] != B); lo = sum(x["win"] <= .4 for x in saved.values() if x["sym"] != B)
print(f"\n승률 60% 이상 {hi}개, 40% 이하 {lo}개, 40~60% 사이 {16 - hi - lo}개")
