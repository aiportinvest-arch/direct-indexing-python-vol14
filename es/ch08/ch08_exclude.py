# Capítulo 8: se recalcula con precios guardados el costo de excluir sectores y se compara
# la aproximación de la pantalla (raíz de la suma de cuadrados) con los valores reales de 26 combinaciones.
import json, os, sys
from itertools import combinations
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch08/out/.")
          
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

cons = load("constituents.json")["cons"]
px = load("prices.json")["px"]
bench = ser(load("etf_prices.json")["069500"]["px"])
stk = pd.DataFrame({c["code"]: ser(px[c["code"]])
                    for c in cons})
start = bench.index[-1] - pd.Timedelta(days=730)
two = stk.loc[stk.index >= start]
two = two.dropna(axis=1, thresh=int(len(two) * 0.95))
two = two.ffill().dropna(axis=1)
rt = two.pct_change().iloc[1:]
bm = bench.reindex(two.index).ffill().pct_change().iloc[1:]
w = pd.Series({c["code"]: c["w"] for c in cons})[list(two)]
w = w / w.sum()
sec = pd.Series({c["code"]: c["sector"] for c in cons})[list(two)]

def te(drop):            # quitar sectores y reescalar a 1 los pesos restantes
    k = w[~sec.isin(drop)]; k = k / k.sum()
    d = (rt[k.index] * k).sum(axis=1) - bm
    return float(d.std() * np.sqrt(252)) * 100

text = (ROOT / "src_kr" / "data.js").read_text(encoding="utf8")
text = text[text.index("=") + 1:].rstrip().rstrip(";")
D = json.loads(text)
saved = {e["excluded"]: e for e in D["exclude"]}
floor, top5 = te([]), list(saved)
share = w.groupby(sec).sum().sort_values(ascending=False)

EN = dict(zip(['정보기술', '산업재', '금융', '경기소비재', '헬스케어', '소재', '필수소비재', '에너지', '통신서비스', '기타', '유틸리티'],
         ['Tecnología inf.', 'Industria', 'Finanzas', 'Consumo discrec.', 'Salud', 'Materiales', 'Consumo básico', 'Energía', 'Comunicación', 'Otros', 'Servicios públ.']))
print(f"piso (sin quitar nada) {floor:.3f}%")
print("exclusión sola        peso%  recalc.   guard.  sobre piso%p")
one = {}
for s in share.index:
    one[s] = te([s]); v = saved.get(s)
    old = f"{v['te_ann_pct']:.3f}" if v else "-"
    print(f"  {EN[s]:<18}{share[s] * 100:>7.2f}",
          f"{one[s]:>8.3f} {old:>8} {one[s] - floor:>7.2f}")

rows = []
for k in range(2, 6):
    for c in combinations(top5, k):
        true = te(c)
        sq = sum(one[s] ** 2 for s in c)
        screen = np.sqrt(sq)                       # fórmula de la pantalla
        once = np.sqrt(sq - (k - 1) * floor ** 2)  # el piso se cuenta una vez
        gone = sum(share[s] for s in c) * 100
        rows.append((c, gone, true, screen, once))

SHORT = dict(zip(top5, ('Tec', 'Ind', 'Fin', 'Disc', 'Sal')))
def show(r):
    c, sh, t, s, o = r
    n = "·".join(SHORT[x] for x in c)
    n = f"{n:<18}"
    print(f"  {n}{sh:>6.1f} {t:>7.2f} {s:>8.2f} {o:>8.2f}")

two_ = [r for r in rows if len(r[0]) == 2]
print(f"\n{len(rows)} combinaciones, de ellas {len(two_)} de dos sectores")
print("  combinación        peso%    real  pantalla  piso 1 vez")
for r in two_: show(r)
print("  tres o más sectores: los tres mayores valores reales")
big = [r for r in rows if len(r[0]) > 2]
for r in sorted(big, key=lambda r: -r[2])[:3]: show(r)

IT = [r for r in rows if "정보기술" in r[0]]
no = [r for r in rows if "정보기술" not in r[0]]
print("\nerror absoluto medio%p      pantalla  piso 1 vez")
for label, g in (("todas las comb. ", rows), ("con tecnología  ", IT),
                 ("sin tecnología  ", no)):
    e = [np.mean([abs(r[j] - r[2]) for r in g]) for j in (3, 4)]
    print(f"  {label} {len(g):>3} casos {e[0]:>6.2f} {e[1]:>8.2f}")
less = sum(r[3] < r[2] for r in rows)
print(f"combinaciones donde la pantalla queda por debajo del valor real: {less}")

# la covarianza 7x7 (cartera completa, cinco partes sectoriales, referencia) da el valor exacto
c_ = rt * w
part = pd.DataFrame({s: c_.loc[:, sec == s].sum(axis=1)
                     for s in top5})
X = pd.concat([c_.sum(axis=1), part, bm], axis=1)
S = np.cov(X.values.T) * 252
worst = 0
for r in rows:
    keep = 1 - r[1] / 100
    v = [-(s in r[0]) / keep for s in top5]
    v = np.array([1 / keep] + v + [-1.0])
    worst = max(worst, abs(np.sqrt(v @ S @ v) * 100 - r[2]))
print(f"error máximo de los 26 casos con la covarianza {len(S)}×{len(S)}: {worst:.0e}%p")
