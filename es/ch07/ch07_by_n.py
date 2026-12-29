# Capítulo 7: se recalculan con precios guardados los diez tracking error según el número de acciones N,
# se comparan con los datos del sitio y la parte sobre el piso se separa de dos maneras.
import json, os, sys
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch07/out/.")
          
    sys.exit(2)
import numpy as np, pandas as pd
ROOT = Path(os.environ["AIPORT_ROOT"])
CACHE = ROOT / "update" / "pipeline_kr" / "cache_kr"

def load(name):
    p = CACHE / name
    return json.loads(p.read_text(encoding="utf8"))

def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index)
    return s.sort_index().astype(float)

# 1) datos: componentes y pesos, precios de las acciones y del ETF de referencia (KODEX 200)
cons = load("constituents.json")["cons"]
px = load("prices.json")["px"]
bench = ser(load("etf_prices.json")["069500"]["px"])
stk = pd.DataFrame({c["code"]: ser(px[c["code"]])
                    for c in cons if c["code"] in px})
name = {c["code"]: c["name"] for c in cons}
w0 = pd.Series({c["code"]: c["w"] for c in cons})

# 2) solo las acciones con al menos 95% de precios en los últimos 730 días
start = bench.index[-1] - pd.Timedelta(days=730)
two = stk.loc[stk.index >= start]
need = int(len(two) * 0.95)
drop = [c for c in two if two[c].count() < need]
two = two.dropna(axis=1, thresh=need).ffill().dropna(axis=1)
print(f"{len(cons)} componentes → precios de 2 años {two.shape[1]} acciones",
      f"(días hábiles {len(two)}, mínimo {need} días)")
for c in drop:
    NAMES = {"LG씨엔에스": "LG CNS", "달바글로벌": "Dalba Global"}
    print(f"  excluida: {NAMES.get(name[c], name[c])}, {stk[c].count()} días con precio,",
          f"peso {w0[c] * 100:.3f}%")

rt = two.pct_change().iloc[1:]
bm = bench.reindex(two.index).ffill().pct_change().iloc[1:]
tick = [c["code"] for c in cons if c["code"] in rt]
wt = w0[tick] / w0[tick].sum()

def te(w):
    w = w / w.sum()
    d = (rt[w.index] * w).sum(axis=1) - bm
    return float(d.std() * np.sqrt(252)) * 100

# 3) comparación con los datos del sitio
text = (ROOT / "src_kr" / "data.js").read_text(encoding="utf8")
text = text[text.index("=") + 1:].rstrip().rstrip(";")
D = json.loads(text)
a = np.mean([b["te_ann_pct"] * np.sqrt(b["N"])
             for b in D["by_N"]])
floor = D["by_N"][-1]["te_ann_pct"]
print(f"período {rt.index[0].date()} ~ {rt.index[-1].date()},",
      f"a = {a:.2f}, piso = {floor}")
print("  N  peso%   recalc.  guard.  a/√N  resta  resta cuad.")
gap = 0
for b in D["by_N"]:
    N, v = b["N"], te(wt.iloc[:b["N"]])
    gap = max(gap, abs(v - b["te_ann_pct"]))
    q = np.sqrt(max(0, v * v - floor * floor))
    print(f"{N:>3} {b['cum_w'] * 100:>6.1f} {v:>8.3f}",
          f"{b['te_ann_pct']:>8.3f} {a / np.sqrt(N):>6.2f}",
          f"{v - floor:>5.2f} {q:>6.2f}")
print(f"diferencia máxima entre recálculo y valor guardado {gap:.4f}%p")
# 4) primer N en que a/√N queda debajo del valor calculado y N en que toca el piso
low = next(b["N"] for b in D["by_N"]
           if a / np.sqrt(b["N"]) < b["te_ann_pct"])
print(f"primer tramo con a/√N < calculado: N = {low}")
print(f"N en que a/√N iguala el piso = {(a / floor) ** 2:.0f}")
NAMES2 = {"삼성전자": "Samsung Electronics", "SK하이닉스": "SK Hynix"}
print(f"peso de {NAMES2[name[tick[0]]]} + {NAMES2[name[tick[1]]]}",
      f"{wt.iloc[:2].sum() * 100:.1f}%, número efectivo de acciones",
      f"1/Σw² = {1 / (wt ** 2).sum():.1f}")
