# Capítulo 11: medir con dos años de precios el supuesto de la pantalla de '5% operado en cada rebalanceo'.
# Se compran las 50 mayores con los pesos del primer día y se cuenta la parte (un lado) para volver al objetivo en cada intervalo.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch11/out/."); sys.exit(2)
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
    """freq: cada cuánto se vuelve. band: se omite si la mitad de la suma de brechas es menor."""
    per = px.index.to_period(freq); last = np.r_[per[1:] != per[:-1], False]  # último día hábil de cada período (sin el último día)
    v = target.copy(); once = []; sold = 0.0; cost = 0.0
    for i in range(len(px)):
        v = v * (1 + r[i])
        if last[i]:
            tot = v.sum(); t = np.abs(v / tot - target).sum() / 2  # parte operada de un lado (ventas)
            if t > band: once.append(t); sold += t; cost += t * (2 * 5e-4 + 0.002); v = target * tot
    return once, sold / years, cost / years

print(f"50 mayores, {px.index[0].date()}~{px.index[-1].date()} ({years:.2f} años)")
print("costo = operación 5pb x2 + impuesto 0.20% a ventas")
print(f"\n{'objetivo':<12}{'frec.':<9}{'n':>3}{'med.':>7}{'máx.':>7}{'rot.':>7}{'costo':>8}")
for nm, tg in (('pesos hoy', cap), ('iguales', eq)):
    for f, lab in (("M", 'mensual'), ("Q", 'trim.'), ("Y", 'anual')):
        o, turn, c = run(tg, f)
        print(f"{nm:<12}{lab:<9}{len(o):>3}{np.median(o)*100:>6.1f}%{max(o)*100:>6.1f}%{turn*100:>6.1f}%{c*100:>7.3f}%")
print("\nrevisar cada mes y volver solo si la brecha supera la banda (iguales)")
for b in (0.0, 0.05, 0.10):
    o, turn, c = run(eq, "M", b); print(f"  banda {b*100:>4.0f}%: {len(o):>2} veces, rotación {turn*100:>5.1f}%, costo {c*100:.3f}%")
print(f"\nsupuesto de la pantalla (trim., 5%): rotación {0.05*4*100:.1f}%, costo {0.05*4*(2*5e-4+0.002)*100:.3f}%")
