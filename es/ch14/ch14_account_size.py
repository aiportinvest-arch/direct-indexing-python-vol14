# Capítulo 14: recalcular el redondeo a acciones enteras de la pantalla por tamaño de cuenta (23) con los pesos y precios guardados (D.top) y agrandar la cuenta.
import os, sys, re, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch14/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads(re.search(r"const D=(\{.*\});", (ROOT / "src_kr/data.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350
def won(v): return f"KRW {v / 1e6:,.0f}M" if v >= 1e8 else f"KRW {v / 1e6:,.2f}M"

def whole(a, N):  # la misma fórmula de kr_screens.js:119
    T = D["top"][:N]; sw = sum(t["w"] for t in T); held = dev = 0; zero = []
    for t in T:
        sh = math.floor(a * t["w"] / sw / t["px"]); v = sh * t["px"]
        held += v; dev += abs(t["w"] / sw - v / a)
        if sh == 0: zero.append(t)
    cash = a - held
    return (dev + cash / a) / 2, cash, zero

print(f"datos al {D['asof']} · {len(D['top'])} de mayor peso · los precios son cierres en wones ÷ {FX}")
a = round(math.exp(10.3)); dev, cash, zero = whole(a, 50)
print(f"valor inicial: control 10.3 → exp = ${a:,} = {won(a * FX)}, 50 acciones")
print(f"  desviación {dev * 100:.1f}% · efectivo sobrante {won(cash * FX)} · acciones que no se pueden comprar {len(zero)}")
print(f"  desviación menos proporción de efectivo = {abs(dev - cash / a):.2e}  (solo se redondea hacia abajo: son iguales)")
sw = sum(t["w"] for t in D["top"][:50])
NAMES = {"삼성전기": "Samsung Electro-Mechanics", "한화에어로스페이스": "Hanwha Aerospace", "SK": "SK"}
print("  tres que no se pueden comprar con mayor monto objetivo:")
for t in sorted(zero, key=lambda t: -t["w"])[:3]:
    print(f"    {NAMES.get(t['t'], t['t'])}: objetivo KRW {a * t['w'] / sw * FX:,.0f} < 1 acción KRW {t['px'] * FX:,.0f}")

print("\nal agrandar la cuenta (50 acciones)")
for x in (8.5, 9.5, 10.3, 11.5, 12.5, 13.7):
    A = round(math.exp(x)); d, c, z = whole(A, 50)
    print(f"  {won(A * FX):>11}  desv. {d * 100:5.1f}%  efvo. {won(c * FX):>9}  sin comprar {len(z):>2}")
print("\ncambiando el número de acciones con KRW 40.14M")
for N in (10, 20, 30, 50, 75, 100):
    d, c, z = whole(a, N); print(f"  {N:>3} acciones  desviación {d * 100:5.1f}%  sin comprar {len(z):>2}")

def least(N, goal):  # cuenta mínima desde la que la desviación se mantiene en goal o menos (paso 0.05)
    grid = [round(8.5 + 0.05 * k, 2) for k in range(105)]
    bad = [x for x in grid if whole(round(math.exp(x)), N)[0] > goal]
    return won(round(math.exp(max(bad) + 0.05)) * FX) if bad and max(bad) < 13.65 else "fuera de rango"
print("\ncuenta que mantiene la desviación bajo 5%")
for N in (10, 30, 50, 100): print(f"  {N:>3} acciones: {least(N, 0.05)}")
