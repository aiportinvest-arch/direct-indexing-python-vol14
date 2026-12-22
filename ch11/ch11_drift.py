# 11장: 화면의 '재조정 때 거래 비중 5%' 가정을 실제 2년 가격으로 재 본다.
# 상위 50종목을 첫날 목표 비중으로 사고, 정한 주기마다 목표로 되돌릴 때 바꿔야 하는 비중(한쪽 매매)을 센다.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
C = Path(os.environ["AIPORT_ROOT"]) / "update" / "pipeline_kr" / "cache_kr"
load = lambda n: json.loads((C / n).read_text(encoding="utf-8"))
cons = load("constituents.json")["cons"]; PX = load("prices.json")["px"]
end = pd.Timestamp(max(load("etf_prices.json")["069500"]["px"]))

def ser(d):
    s = pd.Series(d, dtype=float); s.index = pd.to_datetime(s.index); return s.sort_index()

px = pd.DataFrame({c["code"]: ser(PX[c["code"]]) for c in cons if c["code"] in PX})
px = px.loc[px.index >= end - pd.Timedelta(days=730)]
px = px.dropna(axis=1, thresh=int(len(px) * 0.95)).ffill().dropna(axis=1).iloc[:, :50]
w = pd.Series({c["code"]: c["w"] for c in cons})[px.columns]; cap = (w / w.sum()).to_numpy(); eq = np.full(50, 1 / 50)
r = px.pct_change().fillna(0).to_numpy(); years = (len(px) - 1) / 252

def run(target, freq, band=0.0):
    """freq: 되돌리는 주기. band: 비중 차이의 절반 합이 이 값보다 작으면 건너뛴다."""
    per = px.index.to_period(freq); last = np.r_[per[1:] != per[:-1], False]  # 기간의 마지막 거래일(끝날 제외)
    v = target.copy(); once = []; sold = 0.0; cost = 0.0
    for i in range(len(px)):
        v = v * (1 + r[i])
        if last[i]:
            tot = v.sum(); t = np.abs(v / tot - target).sum() / 2  # 한쪽(매도) 거래 비중
            if t > band: once.append(t); sold += t; cost += t * (2 * 5e-4 + 0.002); v = target * tot
    return once, sold / years, cost / years

print(f"상위 50종목, {px.index[0].date()}~{px.index[-1].date()} ({years:.2f}년)")
print("비용 = 매매 5bp×2 + 매도 거래세 0.20%")
print("\n목표      주기 횟수 한 번 거래(중앙·최대)  연 회전  연 비용")
for nm, tg in (("오늘 비중", cap), ("동일 비중", eq)):
    for f, lab in (("M", "월"), ("Q", "분기"), ("Y", "연")):
        o, turn, c = run(tg, f)
        print(f"{nm} {lab:<{4 - len(lab)}}{len(o):>4}{np.median(o)*100:>11.1f}%{max(o)*100:>7.1f}%{turn*100:>11.1f}%{c*100:>8.3f}%")
print("\n월마다 보되 어긋난 비중이 기준을 넘을 때만 되돌리기(동일 비중)")
for b in (0.0, 0.05, 0.10):
    o, turn, c = run(eq, "M", b); print(f"  기준 {b*100:>4.0f}%: {len(o):>2}번, 연 회전 {turn*100:>5.1f}%, 연 비용 {c*100:.3f}%")
print(f"\n화면 가정(분기·5%): 연 회전 {0.05*4*100:.1f}%, 연 비용 {0.05*4*(2*5e-4+0.002)*100:.3f}%")
