# Capítulo 15: ¿el reproductor de entradas cambia el valor inicial al abrir la pantalla? Leer la lista de barridos y los controles y calcular el valor tras abrir.
import os, sys, re, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch15/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
rnd = lambda x: math.floor(x + 0.5)  # JS Math.round
s5 = (ROOT / "assets/kr_screens5.js").read_text(encoding="utf-8")
code = "".join((ROOT / "assets" / f"kr_screens{k}.js").read_text(encoding="utf-8") for k in ("", "2", "3", "4", "5")) + (ROOT / "src/index.html").read_text(encoding="utf-8")
lst = re.search(r"\n(\[\[3,'tR',26\].*?\])\.forEach\(\(\[id,sid,n,k\]\)", s5).group(1)
jobs = [(int(a), b, int(c)) for a, b, c in re.findall(r"\[(\d+),'(\w+)',(\d+)", lst)]

def spec(sid):  # definición del control: como etiqueta o como arreglo (pantalla 24)
    m = re.search(rf'<input type="range" id="{sid}"([^>]*)>', code)
    if m: g = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))); return [float(g.get(k, 1)) for k in ("min", "max", "step", "value")]
    return [float(x) for x in re.search(rf"'{sid}',([\d.]+),([\d.]+),([\d.]+),([\d.]+)\]", code).groups()]

print("pantalla control rango/paso inicio pasos casilla después")
moved = []
for scr, sid, steps in jobs:
    lo, hi, st, v = spec(sid)
    i = rnd((v - lo) / (hi - lo) * (steps - 1))  # _sw: el paso más cercano al valor inicial
    new = lo + rnd((hi - lo) * i / (steps - 1) / st) * st  # _rp set(): mueve el control al valor de ese paso
    if abs(new - v) > 1e-9: moved.append((scr, sid, v, new))
    print(f"{scr:>4} {sid:5} {lo:g}~{hi:g} / {st:g}".ljust(26) + f"{v:>6g} {steps:>4} {i:>4} {new:>6g} {'*' if moved and moved[-1][1] == sid else ''}")
print(f"\npantallas cuyo valor se mueve solo con abrir: {len(moved)} de {len(jobs)}\n ", [f"pantalla {a} {b} {c:g}→{d:g}" for a, b, c, d in moved])

def exact_steps(lo, hi, st, v):  # menor número de pasos (10 o más) que pasa exactamente por el valor inicial
    for n in range(10, 400):
        if any(abs(lo + rnd((hi - lo) * i / (n - 1) / st) * st - v) < 1e-9 and i == rnd((v - lo) / (hi - lo) * (n - 1)) for i in range(n)): return n
print("menor número de pasos con que el control de acciones (5-50) pasa exactamente por 10:", exact_steps(5, 50, 1, 10))
