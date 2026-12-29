# Capítulo 4: cuánto depende el valor final de la semana de inicio. Se deja el final y se mueve el inicio de 26 en 26 semanas.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch04/out/."); sys.exit(2)
t = (Path(os.environ["AIPORT_ROOT"]) / "src_kr" / "data2.js").read_text(encoding="utf-8")
S = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["series"]
B, D = "KODEX 200", S["KODEX 200"]["d"]
at = {s: dict(zip(v["d"], v["g"])) for s, v in S.items()}      # casar por fecha (no por posición)
end = D[-1]

print("inicio      KODEX 200   baja vol.   ETF por encima de KODEX 200")
for i in range(0, len(D) - 13, 26):
    d = D[i]; grow = {s: at[s][end] / at[s][d] for s in S if d in at[s]}
    won = sum(v > grow[B] for s, v in grow.items() if s != B)
    print(f"{d}   KRW {grow[B]*1000:6,.0f}  KRW {grow['TIGER 로우볼']*1000:6,.0f}   {won:2d} / {len(grow) - 1}")

# contando todas las semanas de inicio
cnt = sum(at["TIGER 로우볼"][end] / at["TIGER 로우볼"][d] > at[B][end] / at[B][d] for d in D[:-1])
print(f"\nde {len(D) - 1} semanas de inicio, baja vol. termina más alto en: {cnt} ({cnt / (len(D) - 1):.0%})")
ahead = [d for d in D if at["TIGER 로우볼"][d] > at[B][d]]
print(f"arrancando juntos el 2021-11-26, semanas con la línea de baja vol. arriba: {len(ahead)}, la última {ahead[-1]}")
