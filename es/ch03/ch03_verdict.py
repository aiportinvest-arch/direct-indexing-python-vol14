# Capítulo 3: se rehacen los veredictos de factores, ESG y activos desde la tabla guardada (P.etf5y) y se cuentan los '8, 1, 1' de la pantalla.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch03/out/."); sys.exit(2)
s = (Path(os.environ["AIPORT_ROOT"]) / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";").replace("NaN", "null"))
R = [x for x in P["etf5y"] if x["status"] == "계산"]; base = next(x for x in R if x["sym"] == "KODEX 200")
ETF = [x for x in R if x is not base]

def verdict(x, d=0.10, up=0.60, dn=0.40):  # misma regla que build_data_kr.py:77
    ds = x["sharpe"] - base["sharpe"]
    return "우위" if ds >= d and x["win"] >= up else "열위" if ds <= -d and x["win"] <= dn else "구분 안 됨"

print(f"referencia KODEX 200: Sharpe {base['sharpe']:.2f}, volatilidad anual {base['vol'] * 100:.1f}%")
print(f"{'dif.':>6}{'acierto':>8}{'IR':>7}{'TE':>9}  veredicto")
for x in sorted(ETF, key=lambda x: -x["d_sharpe"]):
    v = verdict(x); assert x["verdict"].startswith(v)
    print(f"{x['d_sharpe']:>+7.3f}{x['win'] * 100:>5.0f}%{x['ir']:>+8.2f}{x['te'] * 100:>8.1f}%  { {'우위': 'superior', '열위': 'inferior', '구분 안 됨': 'indistinguible'}[v]:<18}{x['sym']}")
cnt = lambda rows, **k: {v: sum(verdict(x, **k) == v for x in rows) for v in ("우위", "구분 안 됨", "열위")}
print("16 ETF en total:", {{'우위': 'superior', '열위': 'inferior', '구분 안 됨': 'indistinguible'}[k]: n for k, n in cnt(ETF).items()}, "\n  → todos iguales a los veredictos guardados")

# los ETF de factor que cuenta la primera línea de la pantalla son 9 nombres escritos en el código (kr_screens.js:50)
NINE = ["KODEX Top10동일가중", "TIGER 로우볼", "파워 고배당저변동성", "KODEX 우량주", "KODEX 모멘텀주", "KODEX 가치주", "PLUS 고배당주", "KODEX 코리아배당성장", "KODEX 고배당주"]
nine = [x for x in ETF if x["sym"] in NINE]; ten = nine + [x for x in ETF if x["sym"] == "TIGER 모멘텀"]
for name, rows in (("9 en el código", nine), ("10 con TIGER momentum", ten)):
    print(f"{name}: Sharpe sobre la referencia {sum(x['sharpe'] > base['sharpe'] for x in rows)}, no sobre ella {sum(x['sharpe'] <= base['sharpe'] for x in rows)}, superior {cnt(rows)['우위']}")
print("diferencia de +0.10 o más pero no superior:", ", ".join(f"{x['sym']} (acierto {x['win'] * 100:.0f}%)" for x in ETF if x["d_sharpe"] >= 0.10 and verdict(x) != "우위"))

# al mover un poco los umbrales
print("\numbral de Sharpe / umbral de acierto → lista de superiores")
for d, up in ((0.05, 0.60), (0.10, 0.60), (0.15, 0.60), (0.10, 0.55), (0.10, 0.65), (0.10, 0.70)):
    print(f"  {d:.2f} / {up * 100:.0f}% → " + (", ".join(x["sym"] for x in ETF if verdict(x, d, up) == "우위") or "ninguno"))
