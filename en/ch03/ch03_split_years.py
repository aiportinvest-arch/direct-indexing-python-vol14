# Chapter 3: does the 'outperform' measured over 5 years as one block also show year by year? Cut year by year from ETF prices.
# Not the pre-set verdict, but a check to help read it.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch03/out/."); sys.exit(2)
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

print("Sharpe difference (ETF − KODEX 200), each year up to that month")
print(f"{'':<8}" + "".join(f"{str(b.date())[2:7]:>7}" for b in cut[1:]) + f"{'5 yr':>7}  years ahead")
short = lambda n: n.split()[1][:6]
for n in names:
    d = [sharpe(r[n], a, b) - sharpe(r["KODEX 200"], a, b) for a, b in zip(cut, cut[1:])]
    all5 = sharpe(r[n], cut[0], end) - sharpe(r["KODEX 200"], cut[0], end)
    assert round(all5, 6) == round(saved[n]['d_sharpe'], 6)  # same as the stored value
    print(f"{short(n):<8}" + "".join(f"{x:>+7.2f}" for x in d) + f"{all5:>+8.3f}  {sum(x > 0 for x in d)}/5")
print("KODEX 200 return (%):", ", ".join(f"{(base.loc[:b].iloc[-1] / base.loc[:a].iloc[-1] - 1) * 100:+.1f}" for a, b in zip(cut, cut[1:])))

# rolling win rate: 1-year window moved one day at a time, and 5 non-overlapping 1-year windows
print("\nshare of 1-year returns above KODEX 200")
for n in names:
    x, b = r[n].loc[cut[0]:end].iloc[1:].dropna(), r["KODEX 200"]
    cx = (1 + x).rolling(252).apply(np.prod, raw=True); cb = (1 + b.reindex(x.index)).rolling(252).apply(np.prod, raw=True)
    roll = ((cx - cb).dropna() > 0); sep = [px[n].loc[:q].iloc[-1] / px[n].loc[:p].iloc[-1] > base.loc[:q].iloc[-1] / base.loc[:p].iloc[-1] for p, q in zip(cut, cut[1:])]
    print(f"  {short(n):<7} rolling windows {len(roll)}, {roll.mean() * 100:.1f}% (stored {saved[n]['win'] * 100:.1f}), separate windows {sum(sep)}/5")
