# 2장: 세 방식에 '같은 때까지의 정보'만 주면 어떻게 되나.
# 화면의 상위 N·층화는 시험이 끝난 날(오늘)의 비중을, 최적화는 시험 전 1년 수익률만 쓴다.
# 여기서는 시험 시작 직전의 비중을 거꾸로 추정해(주식 수가 그대로라고 가정: 오늘 비중 ÷ 오늘 가격 × 그날 가격)
# 세 방식에 똑같이 주고, 비중을 날마다 되돌리는 경우와 사서 그냥 두는 경우를 나눠 잰다. 표준 결과가 아니라 점검용 근사다.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import nnls

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
C = Path(os.environ["AIPORT_ROOT"]) / "update" / "pipeline_kr" / "cache_kr"
read = lambda f: json.loads((C / f).read_text(encoding="utf-8"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
cons, PX = read("constituents.json")["cons"], read("prices.json")["px"]; bp = ser(read("etf_prices.json")["069500"]["px"])
stk = pd.DataFrame({c["code"]: ser(PX[c["code"]]) for c in cons if c["code"] in PX})
two = stk.loc[stk.index >= bp.index[-1] - pd.Timedelta(days=730)]
two = two.dropna(axis=1, thresh=int(len(two) * 0.95)).ffill().dropna(axis=1)
rt = two.pct_change().iloc[1:]; bm = bp.reindex(two.index).ffill().pct_change().iloc[1:]; mid = len(rt) // 2
tk = [c["code"] for c in cons if c["code"] in rt.columns]
w0 = pd.Series({c["code"]: c["w"] for c in cons})[tk]; today = w0 / w0.sum()
sec = pd.Series({c["code"]: c["sector"] for c in cons})[tk]

def weights_at(i):  # i번째 날의 비중 추정(주식 수 고정)
    v = today / two[tk].iloc[-1] * two[tk].iloc[i]; return (v / v.sum()).sort_values(ascending=False)
past = weights_at(mid)  # two 의 mid 번째 = 적합 구간의 마지막 날
for name, i in (("2년 전", 0), ("시험 직전", mid), ("오늘", -1)):
    w = weights_at(i); print(f"{two.index[i].date()} {name}: 상위 두 종목 {w.iloc[:2].sum() * 100:.1f}%, 정보기술 {w.groupby(sec).sum()['정보기술'] * 100:.1f}%")

def top(W, N): return W.sort_values(ascending=False).iloc[:N]
def strat(W, N):
    out = {}
    for s, sw in W.groupby(sec).sum().items():
        m = W[sec == s].sort_values(ascending=False).iloc[:max(1, int(round(N * sw)))]
        for t, v in (m / m.sum() * sw).items(): out[t] = v
    return pd.Series(out)
def fit(names): return pd.Series(nnls(rt[names].iloc[:mid].values, bm.iloc[:mid].values)[0], index=names)
full = fit(tk)
def reset(w):  # 날마다 같은 비중으로 되돌림(화면의 te 와 같은 가정)
    w = w / w.sum(); r = (rt[w.index].iloc[mid:] * w).sum(axis=1); return float((r - bm.iloc[mid:]).std() * np.sqrt(252) * 100)
def hold(w):  # 시험 직전에 한 번 사서 그대로 둠
    w = w / w.sum(); P = two[w.index].iloc[mid:]; r = (P / P.iloc[0] * w).sum(axis=1).pct_change().iloc[1:]
    return float((r - bm.iloc[mid:]).std() * np.sqrt(252) * 100)

G = {"①화면: 오늘 비중, 날마다 되돌림": (lambda N: today.iloc[:N], lambda N: strat(today, N), reset, today),
     "②시험 직전 비중, 날마다 되돌림": (lambda N: top(past, N), lambda N: strat(past, N), reset, past),
     "③시험 직전 비중, 그대로 보유": (lambda N: top(past, N), lambda N: strat(past, N), hold, past)}
print("\n시험 구간 연 추적 오차(%)")
for name, (f_top, f_strat, how, whole) in G.items():
    print(f"{name}  (197종목 완전 복제 {how(whole):.2f})")
    for N in (20, 50, 100, 150):
        o = fit(full.nlargest(N).index)
        print(f"  N={N:<4} 상위N {how(f_top(N)):>6.2f}   층화 {how(f_strat(N)):>6.2f}   최적화 {how(o):>6.2f}")
big = bm.iloc[mid:].abs().nlargest(3)
print("\n시험 구간에서 KODEX 200 하루 변동이 가장 큰 세 날\n ", ", ".join(f"{d.date()} {bm[d] * 100:+.1f}%" for d in big.index))
