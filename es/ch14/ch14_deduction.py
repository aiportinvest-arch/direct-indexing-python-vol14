# Capítulo 14: comprobar que las dos fórmulas de deducción de acciones extranjeras (kr_panels.js:50, kr_screens5.js:118) coinciden y ver la forma del impuesto que quita vender con pérdida. Solo entradas hipotéticas.
def panels(G, L):  # pantalla 19: compensar → deducir KRW 2.5M → 22%; unidad de G y L: 10,000 wones
    tx = max(0, G - L - 250); t0 = max(0, G - 250); return tx, tx * 0.22, t0 * 0.22
def korean(x):  # pantalla 25: ganancia neta → deducir KRW 2.5M → 22%
    tx = max(0, x - 250); return tx, tx * 0.22

diff = sum(abs(panels(G, L)[1] - korean(max(0, G - L))[1]) > 1e-9 for G in range(0, 5001, 50) for L in range(0, 3001, 50))
print("casillas en que las dos fórmulas difieren:", diff, "/", 101 * 61)

print("\n(montos en unidades de 10,000 wones)\n gan.  pérd. gravable  impto.  ahorro  por 1 de pérdida")
for G, L in ((1500, 500), (1500, 0), (400, 500), (400, 150), (400, 1000), (200, 500), (5000, 3000)):
    tx, t, t0 = panels(G, L); cut = t0 - t
    print(f"{G:>5} {L:>5} {tx:>8} {t:>7.1f} {cut:>8.1f} {'' if not L else f'{cut / L:>12.3f}'}")

print("\nlas pérdidas por encima de la deducción no sirven ese año (ganancia KRW 15M)")
for L in (0, 500, 1000, 1250, 1500, 3000):
    t0, t = panels(1500, L)[2], panels(1500, L)[1]; print(f"  pérdida KRW {L / 100:>5.1f}M → impuesto ahorrado KRW {(t0 - t) / 100:.2f}M")

print("\ndiferencia entre deducir KRW 2.5M y KRW 2.7M (casilla de la pantalla de cambio)")
for G in (200, 260, 1000, 27000):
    a, b = max(0, G - 250) * 0.22, max(0, G - 270) * 0.22; print(f"  ganancia KRW {G / 100:>6,.1f}M: KRW {a / 100:,.3f}M / {b / 100:,.3f}M  diferencia KRW {(a - b) / 100:.3f}M")
