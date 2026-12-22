# 4장: 위험조정성과 표의 값을 가격 원자료에서 다시 계산해 저장값(P.etf5y)과 맞춘다.
# build_data_kr.py 는 import 하지 않고 metrics() 함수만 ast 로 꺼내 쓴다.
import os, sys, ast, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); K = ROOT / "update" / "pipeline_kr"

# 1) metrics() 만 꺼낸다
src = (K / "build_data_kr.py").read_text(encoding="utf-8")
fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "metrics"]
ns = {"np": np, "pd": pd}
exec(compile(ast.Module(body=fn, type_ignores=[]), "build_data_kr.py", "exec"), ns)
metrics = ns["metrics"]

# 2) 가격 원자료와 봉인 목록
EP = json.load(open(K / "cache_kr" / "etf_prices.json", encoding="utf-8"))
SEL = json.load(open(K / "cache_kr" / "etf_selection.json", encoding="utf-8"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
name = {"069500": "KODEX 200"} | {x["code"]: x["name"] for x in SEL["chosen"]}
px = pd.DataFrame({n: ser(EP[c]["px"]) for c, n in name.items()}).dropna(subset=["KODEX 200"])
rets = px.pct_change(fill_method=None); end = px.index[-1]; st = end - pd.DateOffset(years=5)
b = rets["KODEX 200"].loc[st:end].iloc[1:]
s = ser(EP["157450"]["px"]).loc[b.index[0]:end]
rf = float((s.iloc[-1] / s.iloc[0]) ** (252 / (len(s) - 1)) - 1)

# 3) 화면 자료와 대조
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
saved = {x["sym"]: x for x in P["etf5y"]}
print(f"5년 창 {b.index[0].date()} ~ {end.date()}, 거래일 {len(b)}")
print(f"무위험 대용(157450) 연 {rf*100:.2f}%, 저장값 {saved['KODEX 200']['rf']*100:.2f}%")
print("  샤프 소르티노 정보비율 추적오차 일수  ETF")
worst = 0.0
for n in px.columns:
    m = metrics(rets[n].loc[st:end].iloc[1:], b, rf)
    ir = "   — " if np.isnan(m["ir"]) else f"{m['ir']:+.2f}"
    print(f"  {m['sharpe']:.2f}   {m['sortino']:.2f}    {ir}   {m['te']*100:5.1f}%  {m['n_days']}  {n}")
    for k in ("cagr", "vol", "sharpe", "sortino", "te", "beta", "mdd"):
        worst = max(worst, abs(m[k] - saved[n][k]))
print(f"저장값과의 최대 차이(7개 지표 × 17줄): {worst:.1e}")

# 4) 로우볼의 엇갈림을 분자와 분모로 나눈다
lo = rets["TIGER 로우볼"].loc[st:end].iloc[1:]; d = lo - b; q = np.sqrt(252)
print("\n[분해] 초과수익 연평균 / 변동성 / 하방 편차")
for lab, x in (("TIGER 로우볼", lo), ("KODEX 200", b)):
    e = x - rf / 252; down = np.sqrt((np.minimum(e, 0) ** 2).mean()) * q
    print(f"  {e.mean()*25200:5.1f}% / {x.std()*q*100:4.1f}% / {down*100:4.1f}%  {lab}")
print(f"  차이 연평균 {d.mean()*25200:+.1f}%, 추적 오차 {d.std()*q*100:.1f}%, 정보비율 {d.mean()*252/(d.std()*q):+.2f}")

# 5) 무위험 수익률을 바꾸면 샤프 순서가 뒤집히는가
print("\n[무위험 가정] 로우볼 샤프 / KODEX 200 샤프")
for r0 in (0.0, rf, 0.05, 0.08, 0.10):
    f = lambda x: (x.mean() * 252 - r0) / (x.std() * q)
    print(f"  연 {r0*100:5.2f}%: {f(lo):+.2f} / {f(b):+.2f}")

# 6) 252일 환산과 달력 환산
g = float((1 + b).prod()); yrs = (end - b.index[0]).days / 365.25
print(f"\n[연 환산] 누적 {g:.4f}배: 252일 식 {(g**(252/len(b))-1)*100:.1f}%, 달력 {yrs:.2f}년 식 {(g**(1/yrs)-1)*100:.1f}%")

# 7) 가격이 빈 날: 빈 날과 그다음 날의 수익률이 함께 빠진다
print("\n[빈 날] 빠진 수익률, 곱한 누적 → 가격 비율, 샤프 차이 저장 → 메움")
sh = lambda x: (x.mean() * 252 - rf) / (x.std() * q)
for n in px.columns:
    r = rets[n].loc[st:end].iloc[1:]; k = int(r.isna().sum())
    if not k: continue
    p = px[n].loc[st:].dropna(); r2 = px[n].ffill().pct_change(fill_method=None).loc[r.index]
    print(f"  {k}일  {float((1 + r.dropna()).prod()):.3f} → {p.iloc[-1] / p.iloc[0]:.3f}배  {saved[n]['d_sharpe']:+.3f} → {sh(r2) - sh(b):+.3f}  {n}")
