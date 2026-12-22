# 3장: 5년을 한 덩어리로 잰 '우위' 가 해마다도 보이는지, ETF 가격에서 한 해씩 끊어 샤프 차이를 다시 잰다.
# 사전에 정한 판정이 아니라, 판정을 읽는 법을 돕는 점검이다.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
EP = json.loads((C / "etf_prices.json").read_text(encoding="utf-8"))
SEL = {x["name"]: x["code"] for x in json.loads((C / "etf_selection.json").read_text(encoding="utf-8"))["chosen"]}
def ser(code):
    s = pd.Series(EP[code]["px"]); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
names = ["PLUS 고배당주", "TIGER 모멘텀", "RISE ESG사회책임투자", "TIGER 로우볼", "TIME 코스피액티브"]
base = ser("069500"); rf = ser("157450"); px = pd.DataFrame({n: ser(SEL[n]) for n in names}).reindex(base.index); px["KODEX 200"] = base
end = base.index[-1]; r = px.pct_change(fill_method=None)

def sharpe(x, a, b):
    x = x.loc[a:b].iloc[1:].dropna(); f = rf.loc[x.index[0]:b]; g = (f.iloc[-1] / f.iloc[0]) ** (252 / (len(f) - 1)) - 1
    return (x.mean() * 252 - g) / (x.std() * np.sqrt(252))
cut = [end - pd.DateOffset(years=k) for k in range(5, -1, -1)]
s = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8"); P = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";").replace("NaN", "null"))
saved = {x["sym"]: x for x in P["etf5y"]}

print("샤프 차이(ETF − KODEX 200), 그 달까지 1년씩")
print(f"{'':<8}" + "".join(f"{str(b.date())[2:7]:>7}" for b in cut[1:]) + f"{'5년':>7}  앞선 해")
short = lambda n: n.split()[1][:6]
for n in names:
    d = [sharpe(r[n], a, b) - sharpe(r["KODEX 200"], a, b) for a, b in zip(cut, cut[1:])]
    all5 = sharpe(r[n], cut[0], end) - sharpe(r["KODEX 200"], cut[0], end)
    assert round(all5, 6) == round(saved[n]['d_sharpe'], 6)  # 저장값과 같은지
    print(f"{short(n):<8}" + "".join(f"{x:>+7.2f}" for x in d) + f"{all5:>+8.3f}  {sum(x > 0 for x in d)}/5")
print("KODEX 200 수익률(%):", ", ".join(f"{(base.loc[:b].iloc[-1] / base.loc[:a].iloc[-1] - 1) * 100:+.1f}" for a, b in zip(cut, cut[1:])))

# 롤링 승률: 1년 창을 하루씩 민 값과, 겹치지 않는 1년 창 5개로 센 값
print("\n1년 수익률이 KODEX 200 보다 높았던 비율")
for n in names:
    x, b = r[n].loc[cut[0]:end].iloc[1:].dropna(), r["KODEX 200"]
    cx = (1 + x).rolling(252).apply(np.prod, raw=True); cb = (1 + b.reindex(x.index)).rolling(252).apply(np.prod, raw=True)
    roll = ((cx - cb).dropna() > 0); sep = [px[n].loc[:q].iloc[-1] / px[n].loc[:p].iloc[-1] > base.loc[:q].iloc[-1] / base.loc[:p].iloc[-1] for p, q in zip(cut, cut[1:])]
    print(f"  {short(n):<7} 민 창 {len(roll)}개 {roll.mean() * 100:.1f}%(저장 {saved[n]['win'] * 100:.1f}), 안 겹친 창 {sum(sep)}/5")
