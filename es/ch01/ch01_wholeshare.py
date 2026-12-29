# Capítulo 1: se repite en Python la 'desviación del objetivo al comprar solo acciones completas' (kr_screens5.js:222).
# Usa la tabla de las 100 mayores D.top (cierre en wones ÷ 1350 = precio en dólares) y sigue, con la misma fórmula,
# a dónde mueve el reproductor (_rp) el control del tamaño de la cuenta al dibujarse (kr_screens5.js:211, 224-225).
import os, sys, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch01/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load_js(p):
    s = p.read_text(encoding="utf-8"); s = s[s.index("=") + 1:].rstrip().rstrip(";")
    return json.loads(s.replace("NaN", "null"))
D = load_js(ROOT / "src_kr" / "data.js")

def krw(usd):  # la misma conversión que usd() en la pantalla, en millones (M) de wones
    v = usd * 1350
    return f"KRW {v / 1e6:,.2f}M"

def hw(slider, n_i):
    """La misma fórmula de kr_screens5.js:222. Devuelve: cuenta ($), desviación, efectivo sobrante ($), acciones en 0"""
    b = D["by_N"][n_i]; a = round(math.exp(slider))
    T = D["top"][:min(100, b["N"])]; sw = sum(t["w"] for t in T)
    held = dev = 0.0; zero = 0
    for t in T:
        sh = math.floor(a * t["w"] / sw / t["px"])
        held += sh * t["px"]; dev += abs(t["w"] / sw - sh * t["px"] / a); zero += sh == 0
    return a, (dev + (a - held) / a) / 2, a - held, zero

# 1) Valor del control al dibujarse el reproductor: min 8.5, max 13.7, step 0.05, 20 posiciones
mn, mx, st, steps, v0 = 8.5, 13.7, 0.05, 20, 10.3
start = round((v0 - mn) / (mx - mn) * (steps - 1))
snap = mn + round((mx - mn) * start / (steps - 1) / st) * st
print(f"valor inicial del HTML {v0} → posición {start}/{steps - 1} → control {snap:.2f}")

# 2) Los dos valores con el N=50 inicial (value=3)
for s in (v0, round(snap, 2)):
    a, dev, cash, zero = hw(s, 3)
    print(f"  control {s:.2f}: cuenta ${a:,} = {krw(a)}, desviación {dev * 100:.1f}% ({dev * 100:.2f}%)")

# 3) Se cambian el tamaño de la cuenta y el número de acciones
print(f"\n{'control':>7} {'cuenta':>11} {'N':>4} {'desviación':>10} {'sobrante':>11} {'en 0':>5}")
for s, i in ((9.9, 3), (10.4, 1), (10.4, 3), (10.4, 5), (11.0, 3), (12.0, 3), (13.7, 3)):
    a, dev, cash, zero = hw(s, i)
    print(f"{s:>8.2f} {krw(a):>11} {D['by_N'][i]['N']:>4} {dev * 100:>8.2f}% {krw(cash):>11} {zero:>5}")

# 4) Las cinco acciones de precio unitario más alto (se vuelve a multiplicar a wones)
big = sorted(D["top"][:50], key=lambda t: -t["px"])[:5]
print("\ncinco precios más altos entre las 50 mayores:", ", ".join(f"KRW {t['px'] * 1350:,.0f}" for t in big))
print(f"costo de una acción de cada una de las 50 mayores: {krw(sum(t['px'] for t in D['top'][:50]))}")
