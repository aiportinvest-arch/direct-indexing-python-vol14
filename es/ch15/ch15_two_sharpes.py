# Capítulo 15: el Sharpe del mismo KODEX 200 es 0.53 (tabla), 0.85 (constructor) y 1.30 (desarmador). Cambiar de a uno el periodo y la definición para repartir la diferencia.
import os, sys, re, json, math
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch15/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, P = load("src_kr/data4.js", "Q"), load("src_kr/data2.js", "P")
k = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200"); RF = k["rf"]
S = np.array(Q["spy"]); r = S[1:] / S[:-1] - 1; T = len(S)
sh = lambda x, rf: (x.mean() * 52 - rf) / (x.std() * math.sqrt(52))
print(f"libre de riesgo {RF:.2%} · Sharpe de la tabla de desempeño (5 años, diario) {k['sharpe']:.2f}")
print("Sharpe de KODEX 200 (restando la tasa libre / sin restarla)")
for name, a in (("5 años semanales completos", 0), ("tras 52 semanas (constructor)", 52), ("últimas 104 semanas (desarmador)", T - 1 - 104)):
    print(f"  {sh(r[a:], RF):.2f} / {sh(r[a:], 0):.2f}  {name}, desde {Q['dates'][a]}")
a, b, c = sh(r[52:], RF), sh(r[-104:], RF), sh(r[-104:], 0)
print(f"diferencia 0.85 → 1.30: {c - a:+.2f} = periodo {b - a:+.2f} + definición (sin restar la tasa libre) {c - b:+.2f}")

# extremos del control del filtro: las posiciones 2% y 98% de los valores ordenados
w = sorted(Q["w"]); n = len(w); lo, hi = w[math.floor(n * .02)], w[math.floor(n * .98)]
print(f"\n{n} pesos del índice: mín {w[0]:.2%} máx {w[-1]:.2%}\n  extremos del control {lo:.2%} a {hi:.2%}")
out = [(Q["tick"][i], f"{v:.2%}") for i, v in enumerate(Q["w"]) if v > hi]; low = [Q["tick"][i] for i, v in enumerate(Q["w"]) if v < lo]
STK = {"삼성전자": "Samsung Electronics", "SK하이닉스": "SK Hynix", "KB금융": "KB Financial"}
print("  acciones sobre el extremo superior:", ", ".join(f"{STK.get(n, n)} {v}" for n, v in out), "· bajo el inferior", len(low))
print(f"  solo activar la condición (sin mover extremos) deja {sum(lo <= v <= hi for v in Q['w'])} de {n} acciones; peso excluido {sum(v for v in Q['w'] if not lo <= v <= hi):.1%}")
