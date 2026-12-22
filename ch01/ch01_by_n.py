# 1장: 종목 수 화면의 첫 숫자(50개에서 연 추적 오차 10.00%)를 두 길로 확인한다.
# (1) 사이트 자료 src_kr/data.js 의 by_N 표를 읽는다. (2) 같은 표를 cache_kr 가격·구성 자료에서
# build_data_kr.py:27-34 와 같은 식으로 다시 계산해 저장값과 맞춘다(배치는 import 하지 않음).
import os, sys, json, math
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load_js(p):  # 'const D={...};' 꼴의 자료 파일을 JSON 으로
    s = p.read_text(encoding="utf-8"); s = s[s.index("=") + 1:].rstrip().rstrip(";")
    return json.loads(s.replace("NaN", "null"))

D = load_js(ROOT / "src_kr" / "data.js")
BN = D["by_N"]
print(f"자료 기준일 {D['asof']}, 2년 창 {D['period'][0]} ~ {D['period'][1]}, 계산 종목 {D['n_received']}개")
aFit = sum(b["te_ann_pct"] * math.sqrt(b["N"]) for b in BN) / len(BN)   # index.html 163줄
print(f"{'N':>4} {'연 추적 오차':>10} {'담은 비중':>8} {'상관':>7} {'a/√N':>7}")
for b in BN:
    print(f"{b['N']:>4} {b['te_ann_pct']:>9.3f}% {b['cum_w'] * 100:>7.1f}% {b['corr']:>7.4f} {aFit / math.sqrt(b['N']):>6.2f}%")
print(f"a = {aFit:.3f}, 슬라이더 처음 칸 value=3 → N={BN[3]['N']}, 바닥값(마지막 N) {BN[-1]['te_ann_pct']}%")

# ---- 다시 계산: cache_kr 의 구성·가격으로 build_data_kr.py:27-34 와 같은 식 ----
C = ROOT / "update" / "pipeline_kr" / "cache_kr"
CONS = json.load(open(C / "constituents.json", encoding="utf-8"))
PR = json.load(open(C / "prices.json", encoding="utf-8"))
EP = json.load(open(C / "etf_prices.json", encoding="utf-8"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
cons = CONS["cons"]
w0 = pd.Series({c["code"]: c["w"] for c in cons})
stk = pd.DataFrame({c["code"]: ser(PR["px"][c["code"]]) for c in cons if c["code"] in PR["px"]})
bm_px = ser(EP["069500"]["px"]); end = bm_px.index[-1]
two = stk.loc[stk.index >= end - pd.Timedelta(days=730)]
print(f"\n구성 종목 {len(cons)}개, 가격 있는 종목 {stk.shape[1]}개, 2년 창 거래일 {len(two)}일")
two = two.dropna(axis=1, thresh=int(len(two) * 0.95)).ffill().dropna(axis=1)
print(f"95% 이상 가격이 있는 종목 {two.shape[1]}개 (빠진 {stk.shape[1] - two.shape[1]}개)")
rt = two.pct_change().iloc[1:]; bm = bm_px.reindex(two.index).ffill().pct_change().iloc[1:]
tk = [c["code"] for c in cons if c["code"] in rt.columns]; wt = w0[tk] / w0[tk].sum()
def te(wv):
    wv = wv / wv.sum(); r = (rt[wv.index] * wv).sum(axis=1); return float((r - bm).std() * np.sqrt(252))
worst = 0.0
for b in BN:
    v = round(te(wt.iloc[:b["N"]]) * 100, 3); worst = max(worst, abs(v - b["te_ann_pct"]))
    print(f"  N={b['N']:>3}  다시 계산 {v:>7.3f}%  저장 {b['te_ann_pct']:>7.3f}%  {'같음' if v == b['te_ann_pct'] else '다름'}")
print(f"최대 차이 {worst:.3f}%p")
print(f"오늘 비중 합(197종목 원래 비중) {w0[tk].sum():.4f}, 빠진 종목 비중 {1 - w0[tk].sum():.4f}")
