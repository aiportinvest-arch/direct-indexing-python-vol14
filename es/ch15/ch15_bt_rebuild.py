# Capítulo 15: reescribir en Python la función bt() del constructor, compararla con la original de la pantalla ejecutada en node y correr 100 selecciones al azar.
import os, sys, re, json, math, subprocess, shutil
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch15/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, P = load("src_kr/data4.js", "Q"), load("src_kr/data2.js", "P")
RF = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200")["rf"]
PX, SPY, SEC = np.array(Q["px"]), np.array(Q["spy"]), np.array(Q["sector"]); T = len(Q["dates"])

def bt(sector, score, n, every=13, bp=10, seed=1):
    idx = [i for i in range(len(SEC)) if sector is None or SEC[i] == sector]
    w = np.zeros(len(SEC)); R, S, turn, cost = [], [], 0.0, 0.0
    for t in range(52, T - 1):
        fee = 0.0
        if (t - 52) % every == 0:  # rebalanceo: puntaje → primeras n → peso igual
            if score == "mom": v = {i: PX[i, t] / PX[i, t - 26] - 1 for i in idx}
            else:
                h = {i: math.sin(seed * 12.9898 + i * 78.233 + t * 37.719) * 43758.5453 for i in idx}; v = {i: x - math.floor(x) for i, x in h.items()}
            pick = sorted(idx, key=lambda i: -v[i])[:n]; nw = np.zeros(len(SEC)); nw[pick] = 1 / len(pick)
            ch = np.abs(nw - w).sum(); fee = ch * bp / 1e4; cost += fee; turn += ch / 2; w = nw
        g = PX[:, t + 1] / PX[:, t]; r = (w * (g - 1)).sum(); w = w * g / (1 + r)
        R.append((1 - fee, r)); S.append(SPY[t + 1] / SPY[t] - 1)
    r = np.array([x[1] for x in R]); eq = np.cumprod([a * (1 + b) for a, b in R]); yrs = len(r) / 52
    sh = lambda x: (x.mean() * 52 - RF) / (x.std() * math.sqrt(52)); peak = np.maximum.accumulate(np.r_[1, eq])
    return {"cagr": eq[-1] ** (1 / yrs) - 1, "vol": r.std() * math.sqrt(52), "sh": sh(r), "mdd": (np.r_[1, eq] / peak - 1).min(), "turn": turn / yrs, "cost": cost, "spy": sh(np.array(S))}

n_it = int((SEC == "정보기술").sum())  # Tecnología de la información
print(f"datos: {Q['dates'][0]} a {Q['dates'][-1]}, {T} semanas, {Q['n']} acciones ({n_it} de tecnología), libre de riesgo {RF:.2%}")
me = bt("정보기술", "mom", 10)  # Tecnología
KS = ("cagr", "vol", "sh", "mdd", "turn", "cost"); print("Sharpe de KODEX 200", f"{me['spy']:.4f}")
print("          " + "".join(f"{k:>8}" for k in KS) + "\nPython    " + "".join(f"{me[k]:>8.4f}" for k in KS))

node = shutil.which("node")
if node:  # recortar solo las funciones originales y ejecutarlas en node (no se abre pantalla)
    src = (ROOT / "assets/kr_screens2.js").read_text(encoding="utf-8")
    fn = "\n".join(l for l in src[src.index("function stdev"):src.index("const cfgTxt")].splitlines())
    js = (ROOT / "src_kr/data4.js").read_text(encoding="utf-8") + f"\nconst RF={RF!r};\n{fn}\nconst c={{sectors:['정보기술'],score:'mom',n:10,wt:'eq',every:13,bp:10,from:52}},o=bt(c);const s=[];for(let k=1;k<=100;k++)s.push(bt({{...c,score:'rand',seed:k}}).sh);console.log(JSON.stringify([o.cagr,o.vol,o.sh,o.mdd,o.turn,o.cost,s]));"
    o = json.loads(subprocess.run([node, "-"], input=js.encode(), capture_output=True, check=True).stdout)
    print("node orig." + "".join(f"{v:>8.4f}" for v in o[:6]))
for n in (10, 9):
    m = bt("정보기술", "mom", n); rs = [bt("정보기술", "rand", n, seed=k) for k in range(1, 101)]; s = sorted(x["sh"] for x in rs)
    print(f"\n100 selecciones al azar ({n} acciones): mi Sharpe {m['sh']:.2f} · veces que gano {sum(x < m['sh'] for x in s)}")
    print(f"  mediana (fórmula de pantalla s[50]) {s[50]:.4f} · media de los dos centrales {np.median(s):.4f}")
    print(f"  rango 10%-90% {s[10]:.2f}~{s[89]:.2f} · máximo {s[-1]:.2f}\n  veces sobre KODEX 200 ({m['spy']:.2f}) {sum(x > m['spy'] for x in s)} · mediana de rendimiento {sorted(x['cagr'] for x in rs)[50]:.1%}")
    if n == 10 and node: print(f"  diferencia máxima con el original en node {max(abs(a - b['sh']) for a, b in zip(o[6], rs)):.1e}")
