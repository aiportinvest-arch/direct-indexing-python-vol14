# Capítulo 11: recalcular tarjetas y tabla de la pantalla de costo de rebalanceo y cotejar el volumen recuperado dividiendo por 5pb con el registro del motor.
import os, sys, json, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch11/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
P = json.loads(re.search(r"const P=(\{.*\});", (ROOT / "assets" / "kr_data2.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350; won = lambda x: f"KRW {x*FX/1e9:.2f}B" if x * FX >= 1e9 else f"KRW {x*FX/1e6:,.3f}M"

def screen(A=200000, bp=5, p=4, t=0.05, x=0.0005, y=0.0015):
    """inversión, costo en pb, veces al año, parte cambiada cada vez, impuesto a transacciones, impuesto rural"""
    yc = A * bp / 1e4 * 2 * t * p  # assets/kr_screens.js:106
    sell = A * t * p; tax = sell * (x + y)  # assets/kr_panels.js:36
    return yc, sell, tax, tax + yc

yc, sell, tax, tot = screen()
print("estado inicial (KRW 270M, 5pb, trimestral, 5%)")
print(f"  costo de operación {won(yc)}({yc/200000*100:.2f}%), ventas/año {won(sell)}")
print(f"  impuestos {won(tax)}, total {won(tot)}({tot/200000*100:.2f}%)")
print("\ncarga anual (% de la inversión, costo+impuestos)")
print(f"{'parte':<9}{'anual':>13}{'trimestral':>13}{'mensual':>13}")
for t in (0.01, 0.05, 0.10, 0.20):
    cells = [screen(p=p, t=t) for p in (1, 4, 12)]
    print(f"{t*100:>5.0f}%   " + "".join(f"{r[0]/2000:.3f}+{r[2]/2000:.3f}".rjust(13) for r in cells))
print("\ncambiar el costo en pb no cambia el impuesto (trim., 5%)")
for bp in (0, 5, 15, 30):
    r = screen(bp=bp); print(f"  {bp:>2}pb: costo {r[0]/2000:.3f}% + imp. {r[2]/2000:.3f}% = {r[3]/2000:.3f}%")

print("\ntabla del backtest: volumen (= costo x 10000 / 5)")
print("y el costo + impuesto anual que genera")
for o in P["tlh"]:
    turn = o["cost"] * 1e4 / 5; yr = o["years"]
    sold = turn / 2  # ventas y recompras casi mitad y mitad; impuesto de 0.20% solo en ventas
    print(f"  N={o['N']}·{-o['thr']*100:>3.0f}%:{o['n_trades']:>4} op., vol. {turn*100:>5.1f}%, año {o['cost']/yr*100:.3f}% + {sold*0.002/yr*100:.3f}%")
bad = {bp: P["tlh"][0]["cost"] * bp / 5 * 1e4 / 5 for bp in (5, 10)}
print(f"\nsi solo el lote usara 10pb, volumen de la tabla: {bad[5]*100:.1f}% → {bad[10]*100:.1f}% (mal)")
print(f"valor del lote en los datos P.rates.cost_bp = {P['rates']['cost_bp']} (la pantalla no lo lee)")
