# Capítulo 10: recalcular las siete barras de la pantalla del backtest con P.tlh guardado (fórmula en assets/kr_screens.js:99).
import os, sys, re, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch10/out/."); sys.exit(2)
txt = (Path(os.environ["AIPORT_ROOT"]) / "assets" / "kr_data2.js").read_text(encoding="utf-8")
P = json.loads(re.search(r"const P=(\{.*\});", txt, re.S).group(1))

def screen(o, rl, rc, fe):
    L = o["loss_pct_init"]; sv = L * rl; df = L * rc; cs = o["cost"]
    pre = o["pretax_ret_tlh"] - o["pretax_ret_hold"]; fee = fe * o["years"]
    return [L, sv, -df, -cs, pre, -fee, sv - df - cs + pre - fee]

LAB = ["pérdida realizada", "impuesto ahorrado", "impuesto al liquidar", "costo de operación", "diferencia antes de imp.", "comisión", "total"]
print("pantalla inicial (N=100, -5%, tasas 22%/22%, comisión 0.20%)")
for k, v in zip(LAB, screen(P["tlh"][0], .22, .22, .002)): print(f"  {v*100:>7.2f}%  {k}")

print(f"\n{'total':<10}{'0%/0%':>9}{'22%/22%':>9}{'32%/20%':>9}  brecha de tasas p/0")
for x in P["tlh"]:
    row = [screen(x, rl, rc, .002)[-1] for rl, rc in ((0, 0), (.22, .22), (.32, .20))]
    need = -row[0] / x["loss_pct_init"]  # (tasa de deducción - tasa al liquidar) x pérdida realizada = faltante
    print(f"N={x['N']} {-x['thr']*100:>3.0f}%" + "".join(f"{v*100:>8.2f}%" for v in row) + f"{need*100:>9.1f}%p")
o = P["tlh"][0]; z = (o["cost"] + .002 * o["years"]) / o["loss_pct_init"]
print(f"brecha de tasas que necesitaría la primera fila si la diferencia fuera 0: {z*100:.1f}%p")

i = round(32 / 45 * 23); rp = round(i / 23 * 45)  # la caja de reproducción divide 0-45% en 24 pasos
m = screen(o, rp / 100, .20, .002)
print(f"\nprimer valor de la caja: {rp}%, impuesto ahorrado {m[1]*100:.1f}%, al liquidar {-m[2]*100:.1f}%")
