# Capítulo 12: en vez de sumar la ventaja fiscal como constante (xDi), derivarla de 'pérdida realizada x tasa' y llevar el costo rebajado hasta el final.
# Solo entradas sintéticas (precio 6%, dividendo 1.5%, 15 años, comisiones de la pantalla). No es rendimiento real.
def run(rl, rc, h, fade=0.0, Y=15, r=.06, d=.015, td=.15, fee=.002, const=None):
    """Cada año se realiza h del valor como pérdida, se reduce el impuesto en rl y se reinvierte. El costo baja en la pérdida realizada."""
    val = basis = 1.0
    for y in range(Y):
        dist = val * d; tax = dist * td; g = val * (r + d - fee + (const or 0))
        loss = 0 if const is not None else val * h * (1 - fade) ** y
        val += g - tax + loss * rl
        basis += dist - tax - loss + loss * rl  # el impuesto ahorrado vuelve como nuevo costo
    return val - max(0, val - basis) * rc

def equal_const(target, rc, Y=15):
    """ventaja constante (xDi de la pantalla) que da el mismo monto neto"""
    lo, hi = -.02, .05
    for _ in range(60):
        m = (lo + hi) / 2; lo, hi = (m, hi) if run(0, rc, 0, Y=Y, const=m) < target else (lo, m)
    return round(m * 100, 6) + 0

CASES = (('Corea 0/0 ', 0, 0), ('Ext. 22/22', .22, .22), ('EEUU 32/20', .32, .20))
print("ventaja constante anual que da el mismo monto neto (unidad xDi), 15 años")
print(f"{'tasas':<11}{'pérd. 5%':>10}{'baja 30%/año':>15}")
for nm, rl, rc in CASES:
    print(f"{nm}{equal_const(run(rl, rc, .05), rc):>10.2f}%{equal_const(run(rl, rc, .05, .30), rc):>15.2f}%")
print("\n¿supera al ETF índice (0.05%) después de impuestos? (decreciente)")
for nm, rl, rc in CASES:
    print(f"{nm}{(run(rl, rc, .05, .30) / run(0, rc, 0, fee=.0005) - 1)*100:>+10.2f}%")
print("\ncambiando el plazo (decreciente)")
for nm, rl, rc in CASES:
    print(nm, "  ".join(f"{Y} a. {equal_const(run(rl, rc, .05, .30, Y=Y), rc, Y):.2f}%" for Y in (5, 15, 30)))
