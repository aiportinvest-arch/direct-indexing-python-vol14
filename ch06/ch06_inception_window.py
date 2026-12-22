# 6장: '10년 안 상장 이후' 탭의 판정은 기준 ETF 를 같은 기간으로 재는가.
# 저장된 샤프 차이(기준은 언제나 10년)와, 각 ETF 의 상장 이후 기간으로 기준을 다시 잰 차이를 나란히 둔다.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
EP = json.load(open(C / "etf_prices.json", encoding="utf-8"))
SEL = json.load(open(C / "etf_selection.json", encoding="utf-8"))
code = {"KODEX 200": "069500"} | {x["name"]: x["code"] for x in SEL["chosen"]}
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
ref = ser(EP["069500"]["px"]); rf_px = ser(EP["157450"]["px"])

def sharpe(r):
    s = rf_px.loc[r.index[0]:]; rf = (s.iloc[-1] / s.iloc[0]) ** (252 / (len(s) - 1)) - 1
    return float((r.mean() * 252 - rf) / (r.std() * np.sqrt(252)))
def verdict(d, w):
    return "우위" if d >= .1 and w >= .6 else "열위" if d <= -.1 and w <= .4 else "구분 안 됨"

base10 = next(x for x in P["incep"] if x["sym"] == "KODEX 200")
print(f"기준 KODEX 200: {base10['start']}부터, 샤프 {base10['sharpe']:.3f}\n")
print("시작     기준   저장 → 다시 잰 차이  ETF")
n_old, n_new = [], []
for x in P["incep"]:
    if x["sym"] == "KODEX 200": continue
    p = ser(EP[code[x["sym"]]]["px"]).reindex(ref.index)
    b = ref.pct_change(fill_method=None).loc[p.dropna().index[0]:].iloc[1:]
    own = x["sharpe"] - sharpe(b)
    old, new = verdict(x["d_sharpe"], x["win"]), verdict(own, x["win"]); n_old.append(old); n_new.append(new)
    if x["start"] > "2016-12-01":
        print(f"{x['start'][2:]} {sharpe(b):.3f}  {x['d_sharpe']:+.3f} → {own:+.3f}  {x['sym']}")
        if old != new: print(f"                판정: {old} → {new}")
f = lambda v: " · ".join(f"{k} {v.count(k)}" for k in ("우위", "구분 안 됨", "열위"))
print(f"\n화면의 개수   {f(n_old)}\n같은 기간으로 {f(n_new)}")
