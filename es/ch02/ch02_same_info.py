# Capítulo 2: qué pasa si los tres métodos reciben información solo hasta la misma fecha.
# En pantalla, las N mayores y la estratificada usan los pesos del último día (hoy); el optimizador solo rendimientos previos a la prueba.
# Aquí se estiman hacia atrás los pesos previos a la prueba (acciones en circulación sin cambios: peso de hoy / precio de hoy x precio de ese día),
# se dan por igual a los tres y se miden con reajuste diario y comprando y manteniendo. Es una aproximación de control, no un resultado estándar.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import nnls

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch02/out/."); sys.exit(2)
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

def weights_at(i):  # pesos estimados del día i (número de acciones fijo)
    v = today / two[tk].iloc[-1] * two[tk].iloc[i]; return (v / v.sum()).sort_values(ascending=False)
past = weights_at(mid)  # la fila mid de two = último día de la ventana de ajuste
for name, i in (("hace 2 años", 0), ("antes de la prueba", mid), ("hoy", -1)):
    w = weights_at(i); print(f"{two.index[i].date()} {name}: dos mayores {w.iloc[:2].sum() * 100:.1f}%, tecnología {w.groupby(sec).sum()['정보기술'] * 100:.1f}%")

def top(W, N): return W.sort_values(ascending=False).iloc[:N]
def strat(W, N):
    out = {}
    for s, sw in W.groupby(sec).sum().items():
        m = W[sec == s].sort_values(ascending=False).iloc[:max(1, int(round(N * sw)))]
        for t, v in (m / m.sum() * sw).items(): out[t] = v
    return pd.Series(out)
def fit(names): return pd.Series(nnls(rt[names].iloc[:mid].values, bm.iloc[:mid].values)[0], index=names)
full = fit(tk)
def reset(w):  # se vuelve cada día a los mismos pesos (mismo supuesto que el te de la pantalla)
    w = w / w.sum(); r = (rt[w.index].iloc[mid:] * w).sum(axis=1); return float((r - bm.iloc[mid:]).std() * np.sqrt(252) * 100)
def hold(w):  # se compra una vez antes de la prueba y se mantiene
    w = w / w.sum(); P = two[w.index].iloc[mid:]; r = (P / P.iloc[0] * w).sum(axis=1).pct_change().iloc[1:]
    return float((r - bm.iloc[mid:]).std() * np.sqrt(252) * 100)

G = {"(1) pantalla: pesos de hoy, reajuste diario": (lambda N: today.iloc[:N], lambda N: strat(today, N), reset, today),
     "(2) pesos previos, reajuste diario": (lambda N: top(past, N), lambda N: strat(past, N), reset, past),
     "(3) pesos previos, comprar y mantener": (lambda N: top(past, N), lambda N: strat(past, N), hold, past)}
print("\ntracking error anual en el período de prueba (%)")
for name, (f_top, f_strat, how, whole) in G.items():
    print(f"{name}  (réplica completa de 197: {how(whole):.2f})")
    for N in (20, 50, 100, 150):
        o = fit(full.nlargest(N).index)
        print(f"  N={N:<4} N mayores {how(f_top(N)):>6.2f}   estratif. {how(f_strat(N)):>6.2f}   optimiz. {how(o):>6.2f}")
big = bm.iloc[mid:].abs().nlargest(3)
print("\ntres días de mayor variación diaria de KODEX 200 en la prueba\n ", ", ".join(f"{d.date()} {bm[d] * 100:+.1f}%" for d in big.index))
