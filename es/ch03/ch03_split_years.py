# Capítulo 3: ¿el 'superior' medido en 5 años como un bloque se ve también año por año? Se corta año a año desde los precios de los ETF.
# No es el veredicto fijado de antemano, sino una revisión para leerlo mejor.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch03/out/."); sys.exit(2)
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

print("diferencia de Sharpe (ETF − KODEX 200), cada año hasta ese mes")
print(f"{'':<8}" + "".join(f"{str(b.date())[2:7]:>7}" for b in cut[1:]) + f"{'5 a.':>7}  años delante")
short = lambda n: n.split()[1][:6]
for n in names:
    d = [sharpe(r[n], a, b) - sharpe(r["KODEX 200"], a, b) for a, b in zip(cut, cut[1:])]
    all5 = sharpe(r[n], cut[0], end) - sharpe(r["KODEX 200"], cut[0], end)
    assert round(all5, 6) == round(saved[n]['d_sharpe'], 6)  # igual al valor guardado
    print(f"{short(n):<8}" + "".join(f"{x:>+7.2f}" for x in d) + f"{all5:>+8.3f}  {sum(x > 0 for x in d)}/5")
print("rendimiento de KODEX 200 (%):", ", ".join(f"{(base.loc[:b].iloc[-1] / base.loc[:a].iloc[-1] - 1) * 100:+.1f}" for a, b in zip(cut, cut[1:])))

# tasa de acierto móvil: ventana de 1 año corrida día a día, y 5 ventanas de 1 año sin traslape
print("\nproporción de rendimientos de 1 año por encima de KODEX 200")
for n in names:
    x, b = r[n].loc[cut[0]:end].iloc[1:].dropna(), r["KODEX 200"]
    cx = (1 + x).rolling(252).apply(np.prod, raw=True); cb = (1 + b.reindex(x.index)).rolling(252).apply(np.prod, raw=True)
    roll = ((cx - cb).dropna() > 0); sep = [px[n].loc[:q].iloc[-1] / px[n].loc[:p].iloc[-1] > base.loc[:q].iloc[-1] / base.loc[:p].iloc[-1] for p, q in zip(cut, cut[1:])]
    print(f"  {short(n):<7} ventanas móviles {len(roll)}, {roll.mean() * 100:.1f}% (guardado {saved[n]['win'] * 100:.1f}), sin traslape {sum(sep)}/5")
