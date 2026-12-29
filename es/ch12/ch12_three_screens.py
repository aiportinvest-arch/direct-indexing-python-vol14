# Capítulo 12: pasar a Python las fórmulas de las tres pantallas y correrlas con valores iniciales y tasas de los botones.
# Ninguna de las tres pantallas lee datos del lote, así que corre sin el código del sitio.
FX = 1350

def won(x, sign=False):
    v = abs(x) * FX; s = f"KRW {v/1e9:.3f}B" if v >= 1e9 else f"KRW {v/1e6:,.2f}M"
    return ("-" if x < 0 else "+" if sign else "") + s

def net(a, p, f, e):  # assets/kr_screens.js:115
    """ventaja fiscal, diferencia antes de imp., comisión, comisión del ETF (% anual) -> ventaja neta, comisión de equilibrio"""
    return a + p - f + e, a + p + e

def three(A=200000, Y=10, M=7, e1=.05, e2=.6, x=0, e3=.2, t=.3, d=.1):  # src/index.html:230-232
    cost = {"ETF índice": -e1, "ETF activo": x - e2, "Directo": -e3 + t - d}
    return {k: (c, A * (1 + (M + c) / 100) ** Y) for k, c in cost.items()}

def after_tax(tl, adv=.4, A=200000, Y=15, r=6, d=1.5, td=15, ac=.5, df=.2, e1=.05, e2=.6):  # assets/kr_screens.js:124-125
    def calc(fee, extra, ad):
        val = basis = A
        for _ in range(Y):
            dist = val * (d + extra) / 100; tax = dist * td / 100
            val = val + val * (r + d - fee + ad) / 100 - tax; basis += dist - tax
        return val - max(0, val - basis) * tl / 100
    return calc(e1, 0, 0), calc(e2, ac, 0), calc(df, 0, adv)

n, be = net(.4, -.5, .3, .05)
print(f"ventaja tras costos: neta {n:+.2f}%, comisión de equilibrio {be:+.2f}%")
print("  comisión de equilibrio según la diferencia (ETF 0.05%)")
print("  diferencia  vent. 0.4%  vent. 0.8%  vent. 1.2%")
for p in (0, -.25, -.5, -1):
    print(f"  {p:>7.2f}%" + "".join(f"{net(a, p, 0, .05)[1]:>+11.2f}%" for a in (.4, .8, 1.2)))

print("\ntres enfoques, valores iniciales (KRW 270M, 10 años, 7%)")
R = three(); base = R["ETF índice"][1]
for k, (c, v) in R.items(): print(f"  {k}: {round(c, 9) + 0:+.2f}%p/año → {won(v)} (vs índice {won(v - base, True)})")
v = three(t=.4)["Directo"]; print(f"  con solo ventaja 0.4, Directo {v[0]:+.2f}%p → {won(v[1] - base, True)}")

print("\nescenario neto (KRW 270M, 15 años): Directo - ETF índice")
print(f"  {'tasa larga':<16}{'vent. 0.4%':>13}{'vent. 0%':>13}{'ETF índice':>13}")
for nm, tl in (('0% (nacional)', 0), ('20% (EE. UU.)', 20), ('22% (exterior)', 22)):
    i, _, c = after_tax(tl); z = after_tax(tl, adv=0)[2]
    print(f"  {nm:<16}{won(c - i, True):>13}{won(z - i, True):>13}{won(i):>13}")
i, b, c = after_tax(22); print(f"  con 22%: Activo {won(b)} ({won(b - i, True)}), Directo {won(c)}")

print("\nventaja con la que los dos montos netos se igualan (bisección)")
for tl in (0, 22):
    out = []
    for Y in (5, 15, 30):
        lo, hi = 0., 2.
        for _ in range(60):
            m = (lo + hi) / 2; i, _, c = after_tax(tl, adv=m, Y=Y); lo, hi = (m, hi) if c < i else (lo, m)
        out.append(f"{Y} a. {m:.3f}%")
    print(f"  tasa larga {tl:>2}%: " + ", ".join(out))
