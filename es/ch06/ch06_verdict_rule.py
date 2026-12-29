# Capítulo 6: rehacer los veredictos con el Sharpe y la tasa guardados, y contar el margen hasta el límite y la sensibilidad a los umbrales.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch06/out/."); sys.exit(2)
t = (Path(os.environ["AIPORT_ROOT"]) / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
base = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200")
R = [x for x in P["etf5y"] if x["sym"] != "KODEX 200"]

def verdict(x, s=0.10, w=0.60):
    d = x["sharpe"] - base["sharpe"]
    if d >= s and x["win"] >= w: return "우위"
    if d <= -s and x["win"] <= round(1 - w, 10): return "열위"
    return "구분 안 됨"

same = sum(x["verdict"].startswith(verdict(x)) for x in R)
L = {'우위': 'superior', '열위': 'inferior', '구분 안 됨': 'indistinto'}; print(f"filas iguales al veredicto guardado: {same} / {len(R)}")
print("\ndif. Sharpe  tasa  veredicto     ETF")
for x in sorted(R, key=lambda x: -x["d_sharpe"]):
    print(f"  {x['d_sharpe']:+.3f}  {x['win']*100:5.1f}%  {L[verdict(x)]:<12}  {x['sym']}")

print("\n[ETF que cumplen una sola condición]")
for x in R:
    a, b = x["d_sharpe"] >= .1, x["win"] >= .6; c, d = x["d_sharpe"] <= -.1, x["win"] <= .4
    if a != b: print(f"  lado superior: {'solo Sharpe' if a else 'solo tasa'}  {x['sym']}")
    if c != d: print(f"  lado inferior: {'solo Sharpe' if c else 'solo tasa'}  {x['sym']}")

print("\n[Umbrales] Sharpe / tasa → superior · indistinto · inferior")
for s, w in ((.10, .60), (.05, .55), (.15, .65), (.10, .50), (.10, .70), (.0, .60), (.0, .50)):
    v = [verdict(x, s, w) for x in R]; tag = "  ← registrado" if (s, w) == (.10, .60) else ""
    print(f"  ±{s:.2f} / {w*100:.0f}%·{(1-w)*100:.0f}% → {v.count('우위')} · {v.count('구분 안 됨')} · {v.count('열위')}{tag}")
up0 = [x["sym"] for x in R if verdict(x, 0, .6) == "우위"]
print("  superiores con ±0.00 / 60%:", ", ".join(up0))

# casillas de todo el rango de los controles (Sharpe 0–0.30, tasa 50–80%) con los mismos conteos que lo registrado
grid = [(s / 100, w / 100) for s in range(31) for w in range(50, 81)]
cnt = lambda s, w: tuple(sum(verdict(x, s, w) == k for x in R) for k in ("우위", "열위"))
hit = [g for g in grid if cnt(*g) == (3, 2)]
print(f"\nde {len(grid)} casillas, con 3 superiores y 2 inferiores: {len(hit)} ({len(hit)/len(grid):.0%})")
print(f"  Sharpe en esas casillas {min(h[0] for h in hit):.2f}~{max(h[0] for h in hit):.2f}, tasa {min(h[1] for h in hit)*100:.0f}~{max(h[1] for h in hit)*100:.0f}%")
own = {x["sym"]: verdict(x) for x in R}
same_set = [g for g in hit if all(verdict(x, *g) == own[x["sym"]] for x in R)]
print(f"  de ellas, con los mismos nombres de ETF: {len(same_set)}, Sharpe {min(h[0] for h in same_set):.2f}~{max(h[0] for h in same_set):.2f}, tasa {min(h[1] for h in same_set)*100:.0f}~{max(h[1] for h in same_set)*100:.0f}%")
