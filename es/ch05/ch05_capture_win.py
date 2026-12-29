# Capítulo 5: recalcular desde los precios la captura al alza y a la baja y la tasa móvil de 1 año, y cambiar el intervalo de medida.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch05/out/."); sys.exit(2)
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
print(f"meses {len(mb)}: meses al alza {(mb > 0).sum()}, meses a la baja {(mb < 0).sum()}")
print(f"el primer mes tiene {int((R.index < '2021-12-01').sum())} días desde {R.index[0].date()}, el último mes llega a {R.index[-1].date()}")
print("\nmensual alza baja / diaria alza baja / acierto  ETF")
err = 0.0
for s in px.columns[1:]:
    u, d = capture(*monthly(s)); r = R[s].dropna(); u1, d1 = capture(r, R[B].reindex(r.index)); w, nw = win(s)
    err = max(err, abs(u - saved[s]["up"]), abs(d - saved[s]["down"]), abs(w - saved[s]["win"]))
    print(f"{u*100:4.0f}% {d*100:4.0f}% / {u1*100:4.0f}% {d1*100:4.0f}% / {w*100:3.0f}%  {s}")
print(f"mayor diferencia con lo guardado (alza, baja, acierto): {err:.1e}")

print("\n[Razones cercanas a 1] alza > 1 y baja < 1")
for s in px.columns[1:]:
    u, d = saved[s]["up"], saved[s]["down"]
    if u > 1 and d < 1: print(f"  alza {u:.4f} baja {d:.4f}  {s}")

print("\n[Peso de un mes] quitar uno a uno los meses más movidos (baja vol.)")
r, b = monthly("TIGER 로우볼")
print(f"  todos los meses   alza {capture(r, b)[0]*100:.0f}% baja {capture(r, b)[1]*100:.0f}%")
for lab, m in (("mes al alza", b.idxmax()), ("mes a la baja", b.idxmin())):
    u, d = capture(r.drop(m), b.drop(m))
    print(f"  sin {m:%Y-%m} ({lab} {b[m]*100:+.1f}%) → alza {u*100:.0f}% baja {d*100:.0f}%")

print("\n[Largo de ventana] acierto a 126 / 252 / 504 días (número de ventanas de 252 días)")
for s in ("TIGER 200", "TIGER 로우볼", "PLUS 고배당주", "RISE ESG사회책임투자"):
    print("  " + " / ".join(f"{win(s, n)[0]*100:.0f}%" for n in (126, 252, 504)) + f"  ({win(s)[1]})  {s}")
hi = sum(x["win"] >= .6 for x in saved.values() if x["sym"] != B); lo = sum(x["win"] <= .4 for x in saved.values() if x["sym"] != B)
print(f"\nacierto de 60% o más: {hi}, de 40% o menos: {lo}, entre 40 y 60%: {16 - hi - lo}")
