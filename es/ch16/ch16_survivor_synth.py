# Capítulo 16: ¿qué tan bueno se ve cuando las acciones retiradas salen? Crear un mercado sintético de respuesta conocida. Sin relación con acciones ni desempeño reales.
import math, random, statistics as st

def market(seed, n=200, years=5, mu=0.06, vol=0.40, floor=0.35):
    """Precios semanales de n acciones. La que baja de floor veces su inicio se retira esa semana y deja de cotizar."""
    r = random.Random(seed); m = (mu - vol ** 2 / 2) / 52; s = vol / math.sqrt(52); out = []
    for _ in range(n):
        p, alive = 1.0, True
        for _ in range(52 * years):
            p *= math.exp(m + s * r.gauss(0, 1))
            if p < floor: alive = False; break
        out.append((p, alive))
    return out

cagr = lambda x, y=5: x ** (1 / y) - 1
rows = []
for seed in range(200):  # 200 mercados sintéticos
    M = market(seed); full = st.mean(p for p, _ in M); surv = [p for p, a in M if a]
    top = sorted(surv, reverse=True)[:len(surv) // 2]  # la mitad grande de hoy entre las supervivientes = imita a las del índice de hoy
    rows.append((1 - len(surv) / len(M), cagr(full), cagr(st.mean(surv)), cagr(st.mean(top))))
avg = [st.mean(c) for c in zip(*rows)]
print("media de 200 mercados sintéticos (200 acciones, 5 años, rendimiento esperado 6% anual, volatilidad 40% anual)")
print(f"  proporción retirada en 5 años              {avg[0]:.1%}")
print(f"  rendimiento real comprando las 200         {avg[1]:.1%} anual")
print(f"  rendimiento viendo solo supervivientes     {avg[2]:.1%} anual  (sesgo de supervivencia {100 * (avg[2] - avg[1]):+.1f}%p)")
print(f"  solo la mitad grande de hoy                {avg[3]:.1%} anual  (con anticipación {100 * (avg[3] - avg[1]):+.1f}%p)")
print("\nel sesgo de supervivencia crece con la volatilidad")
for vol in (0.20, 0.30, 0.40, 0.50):
    d = []
    for seed in range(60):
        M = market(seed, vol=vol); surv = [p for p, a in M if a]; d.append((1 - len(surv) / len(M), cagr(st.mean(surv)) - cagr(st.mean(p for p, _ in M))))
    print(f"  volatilidad {vol:.0%}: retiradas {st.mean(x[0] for x in d):5.1%}, sesgo de supervivencia {100 * st.mean(x[1] for x in d):+.1f}%p")
