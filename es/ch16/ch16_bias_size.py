# Capítulo 16: medir el tamaño del sesgo de anticipación con datos reales. ¿Qué tan bueno se vería llevar cinco años atrás los pesos y la composición de hoy?
import os, sys, re, json, math
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch16/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, D = load("src_kr/data4.js", "Q"), load("src_kr/data.js", "D")
PX, W, S = np.array(Q["px"]), np.array(Q["w"]), np.array(Q["spy"]); T = PX.shape[1]; G = PX[:, 1:] / PX[:, :-1]; yrs = (T - 1) / 52

def run(w, every=13):  # volver a los pesos objetivo cada trimestre, costo cero
    w0 = w / w.sum(); w = w0.copy(); eq = 1.0
    for t in range(T - 1):
        if t % every == 0: w = w0.copy()
        r = w @ G[:, t]; eq *= r; w = w * G[:, t] / r
    return eq ** (1 / yrs) - 1
bm = S[-1] ** (1 / yrs) - 1; order = np.argsort(-W)
print(f"{Q['dates'][0]} a {Q['dates'][-1]}, {Q['n']} acciones, KODEX 200 {bm:.1%} anual")
print("\n  anual  frente   qué se llevó atrás")
for name, w in (("pesos de hoy, las 188 acciones", W), ("las 10 de mayor peso hoy", np.where(np.isin(np.arange(len(W)), order[:10]), W, 0)),
                ("188 acciones con peso igual", np.ones(len(W))), ("las 10 mayores de hoy, peso igual", np.isin(np.arange(len(W)), order[:10]) * 1.0)):
    c = run(w); print(f"  {c:>6.1%} {(c - bm) * 100:>+8.1f}%p   {name}")

g = PX[:, -1]  # múltiplo de rendimiento total a cinco años
print("\ncinco grupos por peso de hoy (KODEX 200 es " + f"{S[-1]:.2f}x)\n  grupo     peso    mediana  sobre KODEX")
for k, b in enumerate(np.array_split(order, 5), 1):
    print(f"  {k}  {len(b)} acc.  {W[b].sum() / W.sum():>6.1%}   {np.median(g[b]):.2f}x   {(g[b] > S[-1]).mean():>4.0%}")
back = W / g; back /= back.sum()  # suponer acciones sin cambios y retroceder los pesos cinco años
print("\nretrocediendo los pesos cinco años (acciones fijas)")
STK = {"삼성전자": "Samsung Electronics", "SK하이닉스": "SK Hynix", "KB금융": "KB Financial", "삼성전기": "Samsung Electro-Mechanics"}
for i in order[:4]: print(f"  {STK[Q['tick'][i]]}: hoy {W[i] / W.sum():.1%} ← hace 5 años {back[i]:.1%} ({g[i]:.1f}x en 5 años)")
print(f"  comprando con estos pesos estimados sin tocar: {((back @ g) ** (1 / yrs) - 1):.1%} anual ({((back @ g) ** (1 / yrs) - 1 - bm) * 100:+.1f}%p vs KODEX 200)")

print("\nexcesos a 2 años guardados por la pantalla 01 (con marca de no interpretar)")
print("  " + "  ".join(f"N={b['N']} {b['excess_ann_pct']:+.1f}%p" for b in D["by_N"] if b["N"] in (10, 50, 100, D["n_received"])))
