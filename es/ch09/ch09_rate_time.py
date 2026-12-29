# Capítulo 9: calcular aparte lo que la pantalla marca como 'sin diferencias de tiempo'.
# Mercado sintético, no es rendimiento real.
#  1) si el impuesto ahorrado se invierte desde el mes en que se recibe, ¿cuál es el efecto neto?
#  2) ¿cuánto varía la pérdida realizada en 300 semillas?
#  3) ¿qué sube y qué baja al cambiar el umbral de venta con pérdida?
from ch09_sim_port import sim, won

def later_value(o, rl, rc, g):   # valor al último mes
    M, q = len(o["path"]), (1 + g / 100) ** (1 / 12)
    grown = sum(x * rl / 100 * q ** (M - 1 - k)   # impuesto ahorrado,
                for k, x in enumerate(o["path"]))  # compuesto
    return grown - o["loss"] * rc / 100 - o["cost"]

o = sim()
print("efecto neto según el rendimiento del impuesto ahorrado")
for g in (0, 2, 4, 7):
    a, b = (won(later_value(o, *r, g)) for r in ((22, 22), (32, 20)))
    print(f"  {g}% anual: tasas 22%/22% {a}, 32%/20% {b}")
lo, hi = 0.0, 7.0
for _ in range(50):
    mid = (lo + hi) / 2
    if later_value(o, 22, 22, mid) > 0: hi = mid
    else: lo = mid
print(f"rendimiento que cubre el costo de operación con 22%/22%: {hi:.2f}%")
x = o["cost"] / o["loss"] * 100
print(f"sin tiempo, diferencia de tasas que cubre el costo: {x:.2f}%p")

S = sorted(sim(seed=s)["loss"] for s in range(1, 301))
at = lambda p: S[round(p * (len(S) - 1))]
print("\npérdida realizada en las semillas 1 a 300")
for ko, p in (("mínimo", 0), ("10% inferior", .1), ("mediana", .5),
              ("10% superior", .9), ("máximo", 1)):
    print(f"  {ko} {won(at(p))}")
more = sum(x > o["loss"] for x in S)
print(f"  semillas con más que {won(o['loss'])} de la semilla 7: {more}")

print("\npromedio de las semillas 1 a 100 según el umbral de venta")
for thr in (2, 5, 10, 20):
    R = [sim(thr=thr, seed=s) for s in range(1, 101)]
    n, L, C = (sum(r[k] for r in R) / 100
               for k in ("sells", "loss", "cost"))
    print(f"  {thr:>2}%: {n:.0f} ventas, pérdida {won(L)}, costo {won(C)},",
          f"costo/pérdida {C / L * 100:.2f}%")
