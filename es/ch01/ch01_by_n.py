# Capítulo 1: se comprueba por dos vías la primera cifra de la pantalla de número de acciones (error anual 10.00% con 50).
# (1) Se lee la tabla by_N del archivo de datos del sitio src_kr/data.js. (2) Se recalcula la misma tabla con los precios
# y componentes de cache_kr con la fórmula de build_data_kr.py:27-34 y se compara (el proceso por lotes no se importa).
import os, sys, json, math
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch01/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load_js(p):  # lee como JSON un archivo de datos de la forma 'const D={...};'
    s = p.read_text(encoding="utf-8"); s = s[s.index("=") + 1:].rstrip().rstrip(";")
    return json.loads(s.replace("NaN", "null"))

D = load_js(ROOT / "src_kr" / "data.js")
BN = D["by_N"]
print(f"datos al {D['asof']}, ventana de 2 años {D['period'][0]} ~ {D['period'][1]}, acciones en el cálculo {D['n_received']}")
aFit = sum(b["te_ann_pct"] * math.sqrt(b["N"]) for b in BN) / len(BN)   # index.html línea 163
print(f"{'N':>4} {'error anual':>11} {'peso':>8} {'correl':>7} {'a/√N':>7}")
for b in BN:
    print(f"{b['N']:>4} {b['te_ann_pct']:>9.3f}% {b['cum_w'] * 100:>7.1f}% {b['corr']:>7.4f} {aFit / math.sqrt(b['N']):>6.2f}%")
print(f"a = {aFit:.3f}, inicio del control value=3 → N={BN[3]['N']}, piso (último N) {BN[-1]['te_ann_pct']}%")

# ---- recalcular: misma fórmula de build_data_kr.py:27-34 con los componentes y precios de cache_kr ----
C = ROOT / "update" / "pipeline_kr" / "cache_kr"
CONS = json.load(open(C / "constituents.json", encoding="utf-8"))
PR = json.load(open(C / "prices.json", encoding="utf-8"))
EP = json.load(open(C / "etf_prices.json", encoding="utf-8"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
cons = CONS["cons"]
w0 = pd.Series({c["code"]: c["w"] for c in cons})
stk = pd.DataFrame({c["code"]: ser(PR["px"][c["code"]]) for c in cons if c["code"] in PR["px"]})
bm_px = ser(EP["069500"]["px"]); end = bm_px.index[-1]
two = stk.loc[stk.index >= end - pd.Timedelta(days=730)]
print(f"\ncomponentes {len(cons)}, con precios {stk.shape[1]}, días hábiles en la ventana de 2 años {len(two)}")
two = two.dropna(axis=1, thresh=int(len(two) * 0.95)).ffill().dropna(axis=1)
print(f"acciones con al menos 95% de precios {two.shape[1]} (excluidas {stk.shape[1] - two.shape[1]})")
rt = two.pct_change().iloc[1:]; bm = bm_px.reindex(two.index).ffill().pct_change().iloc[1:]
tk = [c["code"] for c in cons if c["code"] in rt.columns]; wt = w0[tk] / w0[tk].sum()
def te(wv):
    wv = wv / wv.sum(); r = (rt[wv.index] * wv).sum(axis=1); return float((r - bm).std() * np.sqrt(252))
worst = 0.0
for b in BN:
    v = round(te(wt.iloc[:b["N"]]) * 100, 3); worst = max(worst, abs(v - b["te_ann_pct"]))
    print(f"  N={b['N']:>3}  recalculado {v:>7.3f}%  guardado {b['te_ann_pct']:>7.3f}%  {'igual' if v == b['te_ann_pct'] else 'distinto'}")
print(f"diferencia máxima {worst:.3f}%p")
print(f"suma de los pesos de hoy (pesos originales de las 197 acciones) {w0[tk].sum():.4f}, peso de las excluidas {1 - w0[tk].sum():.4f}")
