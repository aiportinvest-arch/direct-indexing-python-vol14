# Capítulo 13: las etiquetas de dirección de la tabla de estudios filtran por prefijo. Contar qué filas conserva cada una y si la línea de fuentes coincide con la tabla.
import os, sys, re, ast
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch13/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
EV = ast.literal_eval(re.search(r"const EV=(\[\[.*?\]\]);", s).group(1))
short = lambda t: re.split(r"[(·“ ]", t)[0]

CAT = __import__("json").loads(re.search(r"DI_CAT=(\{.*\});", (ROOT / "assets/i18n_es.js").read_text(encoding="utf-8")).group(1))
en = lambda t: CAT.get(t, CAT.get(t.strip(), t))  # tabla de textos en español del sitio
CHIPS = {"": "Todos", "우위": "Superior", "조건부": "Condicional", "열위": "Inferior"}  # los valores de las etiquetas son datos en coreano

def screen(f):  # el filtro de kr_screens.js:111
    return [e for e in EV if not f or e[2].startswith(f)]
def exact(f):  # solo si la palabra antes del paréntesis es igual a la etiqueta
    return [e for e in EV if not f or e[2].split("(")[0].strip() == f]

print(f"tabla de estudios: {len(EV)} filas")
for chip in ("", "우위", "조건부", "열위"):  # superior, condicional, inferior
    a, b = screen(chip), exact(chip)
    print(f"  etiqueta {CHIPS[chip]:11} pantalla {len(a)} filas  exacta {len(b)} filas")
    if chip and len(a) != len(b):
        print("     filas de más:", [(en(e[0]), en(e[2])) for e in a if e not in b])

blk = s[s.index("def(21,"):s.index("/* ---- 22 ")]
names = re.search(r"\$\{src\('([^']*?) 공개 자료", blk).group(1).split("·")  # texto antes de «materiales públicos»
table = [short(e[0]) for e in EV]
print("\nnombres en la línea de fuentes:", names)
print("primera palabra en la tabla   :", [short(en(e[0])) for e in EV])
print("solo en la línea de fuentes   :", [n for n in names if not any(n in e[0] for e in EV)])
print("solo en la tabla              :", [short(en(e[0])) for e in EV if not any(n in e[0] for n in names)])

kinds = {}
for e in EV:
    k = "proveedor" if "사업자" in e[3] else "centro universitario" if "대학" in e[3] else "material educativo" if "교육" in e[3] else "este sitio" if "우리" in e[0] else "sin naturaleza en las notas"
    kinds.setdefault(k, []).append(short(en(e[0])))
print("\nnaturaleza de las fuentes según la columna de notas")
for k, v in kinds.items(): print(f"  {k}: {len(v)} filas {v}")
