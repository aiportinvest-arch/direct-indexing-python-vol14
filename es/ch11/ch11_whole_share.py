# Capítulo 11: recalcular la desviación al comprar acciones completas con la misma fórmula de la función r4 de la pantalla,
# y medir cuánto la reduce la alternativa descartada (comprar de a una acción con el efectivo sobrante).
import os, sys, json, re, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch11/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads(re.search(r"const D\s*=\s*(\{.*\});", (ROOT / "src_kr" / "data.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350
won = lambda x: f"KRW {x*FX/1e9:.3f}B" if x * FX >= 1e9 else f"KRW {x*FX/1e6:,.2f}M"
NM = {"SK하이닉스": "SK hynix", "삼성전기": "Samsung Electro-Mech.", "삼성SDI": "Samsung SDI", "현대모비스": "Hyundai Mobis"}

def buy(a, N, topup=False):
    """cuenta a (dólares), N mayores. desviación = (suma de brechas + efectivo) / 2, como src/index.html:209-213"""
    T = D["top"][:N]; sw = sum(t["w"] for t in T); tgt = [a * t["w"] / sw for t in T]; px = [t["px"] for t in T]
    sh = [math.floor(g / p) for g, p in zip(tgt, px)]; cash = a - sum(s * p for s, p in zip(sh, px))
    while topup:  # comprar una acción más de la que más reduce la desviación
        best = min(((abs(tgt[i] - (sh[i] + 1) * px[i]) - abs(tgt[i] - sh[i] * px[i]) - px[i], i) for i in range(N) if px[i] <= cash), default=(0, None))
        if best[1] is None or best[0] >= -1e-9: break
        sh[best[1]] += 1; cash -= px[best[1]]
    dev = (sum(abs(g - s * p) for g, s, p in zip(tgt, sh, px)) / a + cash / a) / 2
    return dev, cash, sum(s == 0 for s in sh), sh

print(f"datos al {D['asof']}, {len(D['top'])} mayores por peso, US$1 = KRW {FX:,}")
a0 = round(math.exp(9.9)); dev, cash, zero, sh = buy(a0, 50)
print(f"estado inicial: cuenta {won(a0)}, 50 acciones → desv. {dev*100:.2f}%")
print(f"  efectivo {won(cash)} ({cash/a0*100:.2f}%), no se pueden comprar: {zero}")
T = D["top"][:50]; sw = sum(t["w"] for t in T); gap = sorted(((t["w"] / sw - s * t["px"] / a0, t["t"], t["px"]) for t, s in zip(T, sh)), reverse=True)
for g, n, p in gap[:4]: print(f"    falta {g*100:.2f}%p: {NM.get(n, n)} (1 acción {won(p)})")
print(f"\n{'ctl':<5}{'cuenta':>11}{'desv.':>10}{'no':>4} |{'de a una':>10}{'efec.':>8}")
for s in (8.5, 9.5, 9.9, 10.5, 11.0, 12.0, 13.1):
    a = round(math.exp(s)); d1, c1, z1, _ = buy(a, 50); d2, c2, z2, _ = buy(a, 50, True)
    assert abs(d1 - c1 / a) < 1e-12  # redondeando solo hacia abajo, desviación = efectivo
    print(f"{s:<5}{won(a):>11}{d1*100:>9.2f}%{z1:>4} |{d2*100:>9.2f}%{c2/a*100:>7.2f}%")
print("\nsegún el número de acciones (cuentas KRW 26.91M / KRW 220M)")
for N in (10, 20, 30, 50, 75, 100):
    x, y = buy(a0, N), buy(round(math.exp(12)), N)
    print(f"  N={N:<4}{x[0]*100:>7.2f}% (no compra {x[2]:>2})  /{y[0]*100:>6.2f}% ({y[2]})")
print("\ndesde estos montos la desviación no vuelve a superar el límite (50)")
grid = [round(math.exp(8.5 + k / 100)) for k in range(0, 521)]
for lim in (0.10, 0.05, 0.02, 0.01):
    over = [k for k, a in enumerate(grid) if buy(a, 50)[0] > lim]
    print(f"  {lim*100:>4.0f}% o menos: " + (f"desde {won(grid[over[-1]+1])}" if over[-1] + 1 < len(grid) else "fuera del rango"))
d23, c23, z23, _ = buy(round(math.exp(10.3)), 50)
print(f"\nestado inicial de la pantalla 'por tamaño' ({won(round(math.exp(10.3)))})")
print(f"  desv. {d23*100:.1f}%, efectivo {won(c23)}, no compra {z23}")
