# Capítulo 1: se extrae de build_site.py la función krx(), que convierte el código de pantalla de EE. UU. en el de Corea, y se ejecuta.
# (1) Cuántos símbolos convierte SYMMAP en cuántos nombres, (2) si aplicar krx a src/screens*.js da
# assets/kr_screens*.js carácter por carácter, (3) cómo cambia la función que muestra montos.
import os, sys, ast, re, warnings
from pathlib import Path
warnings.filterwarnings("ignore", category=SyntaxWarning)   # el aviso por '\d' en la línea 33 de build_site.py no altera el resultado
from collections import defaultdict

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch01/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

# 1) De build_site.py se toman solo SYMMAP y krx (no se corre la construcción completa: borra y reescribe site/ y dist/)
src = (ROOT / "build_site.py").read_text(encoding="utf-8")
body = []
for node in ast.parse(src).body:
    names = {t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)}
    if isinstance(node, ast.FunctionDef): names.add(node.name)
    if names & {"SYMMAP", "krx"}: body.append(node)
ns = {"re": re}
exec(compile(ast.Module(body=body, type_ignores=[]), "build_site.py", "exec"), ns)
SYMMAP, krx = ns["SYMMAP"], ns["krx"]

# 2) Tabla de símbolos: ¿17 símbolos de EE. UU. → cuántos nombres de ETF coreanos?
inv = defaultdict(list)
for k, v in SYMMAP.items(): inv[v].append(k)
print(f"SYMMAP: {len(SYMMAP)} símbolos de EE. UU. → {len(inv)} nombres coreanos")
for v, ks in inv.items():
    if len(ks) > 1: print(f"  dos en uno: {' + '.join(ks)} → {v}")

# 3) Los cinco archivos de código de pantalla: ¿krx(src) == assets/kr_* ?
for i in ["", "2", "3", "4", "5"]:
    a = (ROOT / "src" / f"screens{i}.js").read_text(encoding="utf-8")
    b = (ROOT / "assets" / f"kr_screens{i}.js").read_text(encoding="utf-8")
    k = krx(a)
    nd = sum(1 for x, y in zip(a.splitlines(), b.splitlines()) if x != y)
    print(f"screens{i}.js  original {len(a):>6} car. → convertido {len(k):>6} car.  igual a kr_screens{i}.js={k == b}  líneas cambiadas {nd}")
    for n, (x, y) in enumerate(zip(k.splitlines(), b.splitlines()), 1):
        if x != y:
            j = next((j for j, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
            print(f"    solo difiere la línea {n}: convertido …{x[j - 12:j + 10]}…  copia …{y[j - 12:j + 11]}…")

# 4) Función de montos: se pasa a krx el usd de la línea 132 de index.html
line = (ROOT / "src" / "index.html").read_text(encoding="utf-8").splitlines()[131]
usd_us = re.search(r"usd=x=>.*?;", line).group(0)
usd_kr = krx(usd_us)
print("original:", usd_us)
print("convertido:", usd_kr)

# 5) Etiqueta 'tamaño de la cuenta ($)': kr_screens5.js conserva ($); una regla de i18n_kr.js la muestra en wones
s5 = (ROOT / "assets" / "kr_screens5.js").read_text(encoding="utf-8")
print("etiqueta del campo en kr_screens5.js:", re.search(r"<label>(계좌 크기\(\$\))</label>", s5).group(1))
rule = (ROOT / "assets" / "i18n_kr.js").read_text(encoding="utf-8")
print("la regla existe en i18n_kr.js:", r"[/\(\$\)/g, '(원)']" in rule, "→ en pantalla:", re.sub(r"\(\$\)", "(원)", "계좌 크기($)"))
