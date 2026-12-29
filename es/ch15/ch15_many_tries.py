# Capítulo 15: cuantas más veces se cambia la regla, mejor sale sola «la mejor». Medirlo con 100 selecciones al azar y los resultados de 11 sectores.
import os, sys, re, json, math, random
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch15/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, P = load("src_kr/data4.js", "Q"), load("src_kr/data2.js", "P")
RF = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200")["rf"]
PX, SPY, SEC = np.array(Q["px"]), np.array(Q["spy"]), np.array(Q["sector"]); T = len(Q["dates"]); G = PX[:, 1:] / PX[:, :-1] - 1
sharpe = lambda r: (r.mean() * 52 - RF) / (r.std() * math.sqrt(52))

def bt(idx, n, seed=None):  # versión reducida del bt de ch15_bt_rebuild (solo Sharpe; el costo no entra)
    w = np.zeros(len(SEC)); R = []
    for t in range(52, T - 1):
        if (t - 52) % 13 == 0:
            if seed is None: v = {i: PX[i, t] / PX[i, t - 26] for i in idx}
            else: v = {i: (math.sin(seed * 12.9898 + i * 78.233 + t * 37.719) * 43758.5453) % 1 for i in idx}
            pick = sorted(idx, key=lambda i: -v[i])[:n]; w = np.zeros(len(SEC)); w[pick] = 1 / len(pick)
        r = w @ G[:, t]; R.append(r); w = w * (1 + G[:, t]) / (1 + r)
    return sharpe(np.array(R))

base = sharpe(SPY[53:] / SPY[52:-1] - 1); allidx = list(range(len(SEC)))
print(f"Sharpe de KODEX 200 {base:.2f} (tras las primeras 52 semanas)\n\n11 sectores, misma regla (10 mejores por momento de 6 meses, trimestral)")
SECN = {"정보기술": "Tecnología", "금융": "Finanzas", "경기소비재": "Consumo discrecional", "헬스케어": "Salud", "산업재": "Industria", "소재": "Materiales", "에너지": "Energía", "필수소비재": "Consumo básico", "통신서비스": "Comunicación", "기타": "Otros", "유틸리티": "Servicios públicos"}
print("sector                 acciones tiene  Sharpe regla  Sharpe todas")
beat = 0
for s in dict.fromkeys(Q["sector"]):
    idx = [i for i in allidx if SEC[i] == s]; a, b = bt(idx, 10), bt(idx, 999); beat += a > base
    print(f"{SECN[s]:22} {len(idx):>6} {min(10, len(idx)):>8} {a:>10.2f} {b:>12.2f}")
print(f"sectores sobre KODEX 200: {beat} de 11")

it = [i for i in allidx if SEC[i] == "정보기술"]  # Tecnología
for name, idx in (("18 acciones de tecnología", it), ("las 188 acciones", allidx)):
    s = np.array([bt(idx, 10, k) for k in range(1, 101)]); rng = random.Random(0)
    best = {k: np.mean([max(rng.sample(list(s), k)) for _ in range(4000)]) for k in (1, 5, 11, 20, 50)}
    print(f"\n100 veces 10 al azar de {name}\n  media {s.mean():.2f}, máximo {s.max():.2f}, veces sobre KODEX 200 {(s > base).sum()}")
    print("  Sharpe medio al probar k veces y quedarse con la mejor\n   ", "  ".join(f"k={k} {v:.2f}" for k, v in best.items()))
print("\nprobabilidad de que al menos una de k pruebas quede en el 5% superior: 1-0.95^k\n ", "  ".join(f"k={k} {1 - .95 ** k:.0%}" for k in (1, 5, 11, 20, 50)))
