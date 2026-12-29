# Capítulo 2: reparto de lugares de la muestra estratificada. Se cuenta por sector cuántas acciones tiene en realidad la fila 'N=50'.
import os, sys, json
from pathlib import Path
from collections import defaultdict

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch02/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load_js(f):
    s = (ROOT / "src_kr" / f).read_text(encoding="utf-8"); return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";").replace("NaN", "null"))
D, P = load_js("data.js"), load_js("data2.js")
C = ROOT / "update" / "pipeline_kr" / "cache_kr"
cons = json.loads((C / "constituents.json").read_text(encoding="utf-8"))["cons"]
px = json.loads((C / "prices.json").read_text(encoding="utf-8"))["px"]

# solo las acciones con al menos 95% de precios en la ventana de 2 años (thresh de la línea 27 del lote)
days = sorted({d for s in px.values() for d in s}); last = days[-1]
start = f"{int(last[:4]) - 2}{last[4:]}"; win = [d for d in days if d >= start]
keep = [c for c in cons if sum(d in px[c["code"]] for d in win) >= int(len(win) * 0.95)]
have = defaultdict(int); tot = sum(c["w"] for c in keep); sw = defaultdict(float)
for c in keep: have[c["sector"]] += 1; sw[c["sector"]] += c["w"] / tot
print(f"acciones en el cálculo {len(keep)}, sectores {len(sw)} (n_received de los datos {D['n_received']})")

NS = (20, 50, 100, 150)
print("\nlugares asignados→acciones incluidas")
print(f"{'sector':<8}{'peso':>7}{'accs':>6}" + "".join(f"{'N=' + str(n):>8}" for n in NS))
got = {n: 0 for n in NS}; lost = {n: 0 for n in NS}
for s in sorted(sw, key=lambda s: -sw[s]):
    row = ""
    for n in NS:
        k = max(1, int(round(n * sw[s]))); real = min(k, have[s]); got[n] += real; lost[n] += k - real
        row += f"{str(k) + '→' + str(real):>8}"
    print(f"{s:<6}{sw[s] * 100:>5.1f}%{have[s]:>4}{row}")
print(f"{'total':<8}{'':>7}{sum(have.values()):>6}" + "".join(f"{got[n]:>8}" for n in NS))
print("n_strat guardado:", [r["n_strat"] for r in P["repl"]], "→ recuento", "coincide" if [r["n_strat"] for r in P["repl"]] == [got[n] for n in NS] else "distinto")
print("lugares perdidos por falta de acciones:", [lost[n] for n in NS])

# comparar con el mismo número real: ¿con cuántas mayores se compara la estratificada N=50 (40 acciones)?
r = {x["N"]: x for x in P["repl"]}
print(f"\nfila 'N=50': N mayores, 50 acciones {r[50]['top']}%, estratificada {r[50]['n_strat']} acciones {r[50]['strat']}%")
print(f"fila 'N=150': N mayores, 150 acciones {r[150]['top']}%, estratificada {r[150]['n_strat']} acciones {r[150]['strat']}%")
