# Capítulo 14: pasar la fórmula de la pantalla de costo de cambio (26), ejecutarla con los valores guardados y ver cómo el paso del control, el descuento y los años cambian la conclusión.
import os, sys, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch14/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
p = (ROOT / "assets/kr_panels.js").read_text(encoding="utf-8")
FX = 1350
won = lambda v: f"${v * FX / FX:,.0f}"  # los montos quedan en dólares, como en pantalla

def slider(i):  # <input type="range" id=... min max step value>
    t = re.search(rf'<input type="range" id="{i}"([^>]*)>', s).group(1)
    g = dict(re.findall(r'(\w+)="([^"]*)"', t)); return {k: float(g.get(k, 1)) for k in ("min", "max", "step", "value")}
def snap(v, sl):  # el navegador ajusta el valor a (mínimo + paso × k)
    k = int((v - sl["min"]) / sl["step"] + 0.5); return min(sl["max"], max(sl["min"], sl["min"] + k * sl["step"]))
def tax(V, B, t, Y, r, E):  # kr_screens.js:137
    lump = max(0, max(0, V - B) - E) * t; rem, remB, per = V, B, []
    for y in range(Y):
        f = 1 / (Y - y); sell = rem * f; g = max(0, sell - remB * f); per.append(max(0, g - E) * t)
        remB *= 1 - f; rem = (rem - sell) * (1 + r)
    return lump, per

V, B, Y, r = (slider(i)["value"] for i in ("zV", "zB", "zY", "zR")); Y = int(Y); r /= 100
zE = slider("zE"); print(f"valores iniciales: valor {won(V)}, costo {won(B)}, {Y} años, {r:.0%} anual")
print(f"paso del control de exención anual: ${zE['step']:,.0f}")
for k, name in (("dom", "minoritario coreano"), ("kr", "acciones extranjeras"), ("us", "residente en EE. UU.")):
    m = re.search(rf"{k}: \{{ n: .*?26: \{{ zT: (\d+), zE: (\d+) \}}", p); T, E0 = int(m[1]), int(m[2]); E = snap(E0, zE)
    lump, per = tax(V, B, T / 100, Y, r, E)
    print(f"  {name}: tasa {T}% · etiqueta ${E0:,} → control ${E:,.0f} ({won(E)})")
    print(f"    de una vez {won(lump)} · en partes {won(sum(per))} · por año {[int(x + 0.5) for x in per]}")

print(f"\nKRW 2.5M = ${250e4 / FX:,.0f}\n  impuesto de una vez: {won(tax(V, B, .22, Y, r, 250e4 / FX)[0])} con KRW 2.5M, {won(tax(V, B, .22, Y, r, 2000)[0])} con el valor del control KRW 2.7M")
print("\nimpuesto en partes descontado a hoy (acciones extranjeras, 22%)")
lump, per = tax(V, B, .22, Y, r, 2000)
for d in (0, .03, .06, .08, .10):
    pv = sum(x / (1 + d) ** y for y, x in enumerate(per)); print(f"  descuento {d:4.0%}: {won(pv)}  frente a de una vez {won(pv - lump) if pv >= lump else '-' + won(lump - pv)}")
print("\ncon rendimiento de 0% solo queda el efecto de usar la exención varias veces")
for y in (2, 4, 10):
    l, q = tax(V, B, .22, y, 0, 2000); print(f"  {y:>2} años: {won(sum(q))}  ({won(l - sum(q))} menos que de una vez)")

def end_wealth(split):  # lo traspasado también crece a r; se vende todo en el año 4 y se compara después de impuestos
    n = Y if split else 1; rem, remB, new, basis = V, B, 0.0, 0.0
    for y in range(Y):
        if y < n:
            f = 1 / (n - y); sell = rem * f; g = max(0, sell - remB * f); x = max(0, g - 2000) * .22
            new += sell - x; basis += sell - x; remB *= 1 - f; rem -= sell
        if y < Y - 1: rem *= 1 + r; new *= 1 + r
    left = 0 if split else 2000  # el lado en partes ya usó la exención del año 4
    return new - max(0, new - basis - left) * .22
a, b = end_wealth(False), end_wealth(True)
print(f"\ndinero en mano si se vende todo en el año 4\n  de una vez {won(a)} · en partes {won(b)} · diferencia {won(b - a)}")
