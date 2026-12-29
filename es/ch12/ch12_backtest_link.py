# Capítulo 12: meter en la fórmula de 'la ventaja desaparece tras costos' los valores del backtest del cap. 10 que la pantalla no toma, y revisar la etiqueta de tasas.
import os, sys, json, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch12/out/."); sys.exit(2)
A = Path(os.environ["AIPORT_ROOT"]) / "assets"
read = lambda n: json.loads(re.search(r"const P=(\{.*\});", (A / n).read_text(encoding="utf-8"), re.S).group(1))
KR, US = read("kr_data2.js"), read("data2.js")
nm = lambda o: f"N={o['N']}·-{o['thr']*100:.0f}%"

print("1) ¿con qué tasas se calculó el 'después de impuestos x%' (net_ann_pct)?")
print(f"  {'':<14}{'guard.':>7}{'22/22':>8}{'32/20':>8}")
for tag, P in (('Corea', KR), ('EEUU', US)):
    for o in P["tlh"]:
        f = lambda rl, rc: (o["loss_pct_init"] * (rl - rc) - o["cost"]) / o["years"] * 100
        print(f"  {tag} {nm(o):<10}{o['net_ann_pct']*100:>7.2f}%{f(.22, .22):>7.2f}%{f(.32, .20):>7.2f}%")
print(f"  tasas en los datos: Corea {KR['rates']['r_loss']}/{KR['rates']['r_liq']}, EEUU {US['rates']['r_loss']}/{US['rates']['r_liq']}")
print("  tasas en el texto de la pantalla:", re.search(r"\(\uc138\uc728 ([^,]+),", (A / "kr_screens.js").read_text(encoding="utf-8")).group(1))

print("\n2) backtest en la fórmula de ventaja neta (comisión 0.30%, ETF 0.05%)")
print(f"  {'':<14}{'vent.':>6}{'antes':>8}{'neta':>7}{'equil.':>10}")
for tag, P, rl, rc in (('Corea', KR, .22, .22), ('Corea*', KR, .32, .20), ('EEUU', US, .32, .20)):
    for o in P["tlh"]:
        y = o["years"]; a = o["loss_pct_init"] * (rl - rc) / y * 100
        p = ((1 + o["pretax_ret_tlh"]) ** (1 / y) - (1 + o["pretax_ret_hold"]) ** (1 / y)) * 100 - o["cost"] / y * 100
        print(f"  {tag:<5} {nm(o):<10}{a:>6.2f}%{p:>8.2f}%{a+p-.3+.05:>7.2f}%{a+p+.05:>8.2f}%")
print("  * backtest de la versión de Corea con tasas 32/20")
print("  antes = diferencia de rendimiento compuesto anual - costo")
