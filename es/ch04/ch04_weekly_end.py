# Capítulo 4: recalcular desde la serie semanal guardada los valores finales, las dos fechas y las tablas de 1 y 3 años.
import os, sys, re, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch04/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
S = P["series"]; k = S["KODEX 200"]; n = len(k["g"])

# 1) etiqueta del último punto y fecha real del precio
px = json.load(open(ROOT / "update/pipeline_kr/cache_kr/etf_prices.json", encoding="utf-8"))["069500"]["px"]
print(f"puntos semanales {n}, etiquetas {k['d'][0]} ~ {k['d'][-1]}")
print(f"última fecha en los precios {max(px)}, fecha de la pantalla {P['asof']}")

# 2) cómo el valor final pasa a texto en pantalla: toFixed(2) → '$2.11' → KRW (2.11 × 1000)
def won(g):
    a, b = re.fullmatch(r"\$(\d+)\.(\d\d)", f"${g:.2f}").groups()
    return round(float(a + "." + b) * 1000)
print("\n[Valor final] valor guardado → texto en pantalla (antes de redondear)")
for s in ("KODEX 200", "KODEX Top10동일가중", "TIGER 로우볼", "KODEX 우량주", "KODEX 가치주", "TIME 코스피액티브"):
    g = S[s]["g"][-1]; print(f"  {g:.4f} → KRW {won(g):,} (KRW {g*1000:,.1f})  {s}")

# 3) por qué hay dos fechas: la barra antigua está fija en max=260
src = (ROOT / "assets" / "kr_screens4.js").read_text(encoding="utf-8")
mx = int(re.search(r'id="gSc" min="2" max="(\d+)"', src).group(1))
print(f"\n[Fechas] barra antigua max={mx} → d[{mx-1}] = {k['d'][mx-1]} (valor {k['g'][mx-1]})")
print(f"       reproductor nuevo, último d[{n-1}] = {k['d'][n-1]} (valor {k['g'][n-1]})")

# 4) tablas de 1 y 3 años (semanales): el numerador del Sharpe difiere del de 5 años
def sd(r):
    m = sum(r) / len(r); return math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))
def calc(sym, Y):
    rf = next(x["rf"] for x in P["etf5y"] if x["sym"] == sym)
    g = S[sym]["g"]; m = min(len(g) - 1, round(52 * Y)); a = g[len(g) - 1 - m:]
    r = [a[i + 1] / a[i] - 1 for i in range(len(a) - 1)]
    cagr = (a[-1] / a[0]) ** (52 / len(r)) - 1; vol = sd(r) * math.sqrt(52)
    pk, mdd = a[0], 0.0
    for v in a: pk = max(pk, v); mdd = min(mdd, v / pk - 1)
    return cagr, vol, (cagr - rf) / vol, (sum(r) / len(r) * 52 - rf) / vol, mdd
print("\n[Por período] rend. anual / volatilidad / Sharpe de pantalla / Sharpe con media aritmética / caída")
for s in ("KODEX 200", "TIGER 로우볼", "PLUS 고배당주"):
    for Y in (1, 3, 5):
        c, v, sh, sh2, md = calc(s, Y)
        print(f"  {Y}a {c*100:5.1f}% / {v*100:4.1f}% / {sh:5.2f} / {sh2:5.2f} / {md*100:.1f}%  {s}")
    x = next(y for y in P["etf5y"] if y["sym"] == s)
    print(f"  tabla de 5 años (diaria)  Sharpe {x['sharpe']:.2f}, caída {x['mdd']*100:.1f}%")
