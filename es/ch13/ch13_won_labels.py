# Capítulo 13: por qué la pantalla en coreano imprime mal el nombre de la cuenta. Pasar a Python las reglas de dólar a won y reproducirlo.
import os, sys, re, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch13/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def js_round(x): return int(x + 0.5)  # Math.round de JS (números positivos)
def fmt(v):  # i18n_kr.js:9
    return re.sub(r"\.?0+$", "", f"{v / 1e8:.2f}") + "억 원" if v >= 1e8 else f"{js_round(v / 1e4):,}만 원"  # 100 millones de wones / 10,000 wones
num = lambda s: float(s.replace(",", ""))
RULES = [  # reglas de dólar de i18n_kr.js:11-14, en orden
    (r"\(\$\)", lambda m: "(원)"),  # (wones)
    (r"\$(\d+)\.(\d\d)(?!\d)", lambda m: f"{js_round(float(m[1] + '.' + m[2]) * 1000):,}원"),  # wones
    (r"\$(\d[\d,]*)k(?![A-Za-z])", lambda m: fmt(num(m[1]) * 1000 * 1350)),
    (r"\$(\d[\d,]*)(?![\d,])", lambda m: fmt(num(m[1]) * 1350)),
]
def tr(s, rules=RULES):
    for rx, f in rules: s = re.sub(rx, f, s)
    return s
cat = json.loads(re.search(r"DI_CAT=(\{.*\});", (ROOT / "assets/i18n_ko.js").read_text(encoding="utf-8")).group(1))
src = (ROOT / "assets/i18n_kr.js").read_text(encoding="utf-8")
print("tabla de textos en coreano:", len(cat), "líneas; rótulos de monto mínimo con K:", sum(bool(re.search(r"\$\d+K", k)) for k in cat))
print("regla con k minúscula en el código:", "k(?![A-Za-z])/g" in src, "| regla con K mayúscula:", "K(?![A-Za-z])/g" in src)

# rótulos del gráfico: marcas '$'+v.toFixed(0)+'K', línea 'Mi cuenta $'+a.toFixed(1)+'K'
print("\ntexto original → tras la sustitución (pantalla en coreano hoy)")
for s, usd in [("$0K", 0), ("$250K", 250e3), ("Mi cuenta $5.0K", 5e3), ("Mi cuenta $20.0K", 20e3), ("Mi cuenta $100.0K", 100e3), ("$1,000", 1e3), ("$100,000", 1e5)]:
    print(f"{s} → {tr(s)}  (debía decir: {fmt(usd * 1350)})")

# regla corregida: acepta decimales y k o K, y se prueba antes de la regla de dos decimales (múltiplo)
FIX = [RULES[0], (r"\$(\d[\d,]*(?:\.\d+)?)[kK](?![A-Za-z])", lambda m: fmt(num(m[1]) * 1000 * 1350))] + RULES[1:2] + RULES[3:]
print("\ncon la regla corregida")
for s in ("$0K", "$250K", "Mi cuenta $5.0K", "Mi cuenta $20.0K", "$1.85", "$1,000"):
    print(f"{s} → {tr(s, FIX)}")
