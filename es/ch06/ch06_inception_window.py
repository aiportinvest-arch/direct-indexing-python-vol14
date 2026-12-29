# Capítulo 6: el veredicto de la pestaña «desde la cotización, últimos 10 años», ¿mide la referencia en el mismo período?
# Se ponen lado a lado la diferencia de Sharpe guardada (referencia siempre a 10 años) y la de la referencia medida en el período de cada ETF.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch06/out/."); sys.exit(2)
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
L = {'우위': 'superior', '열위': 'inferior', '구분 안 됨': 'indistinto'}; print(f"referencia KODEX 200: desde {base10['start']}, Sharpe {base10['sharpe']:.3f}\n")
print("inicio   ref.   guardada → nueva difer.    ETF")
n_old, n_new = [], []
for x in P["incep"]:
    if x["sym"] == "KODEX 200": continue
    p = ser(EP[code[x["sym"]]]["px"]).reindex(ref.index)
    b = ref.pct_change(fill_method=None).loc[p.dropna().index[0]:].iloc[1:]
    own = x["sharpe"] - sharpe(b)
    old, new = verdict(x["d_sharpe"], x["win"]), verdict(own, x["win"]); n_old.append(old); n_new.append(new)
    if x["start"] > "2016-12-01":
        print(f"{x['start'][2:]} {sharpe(b):.3f}  {x['d_sharpe']:+.3f} → {own:+.3f}  {x['sym']}")
        if old != new: print(f"                veredicto: {L[old]} → {L[new]}")
f = lambda v: " · ".join(f"{L[k]} {v.count(k)}" for k in ("우위", "구분 안 됨", "열위"))
print(f"\nconteo en pantalla    {f(n_old)}\ncon mismo período     {f(n_new)}")
