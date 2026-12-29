# Capítulo 7: ¿cuándo acierta la curva a/√N y cuándo falla?
# Se comprueba en un mercado sintético (no son datos reales). 200 acciones,
# rendimiento diario = factor común + factor propio, semilla fija.
#  A: índice equiponderado, N acciones al azar en montos iguales
#  B: índice concentrado, las N mayores en orden (misma regla que la pantalla)
#  C: como B, pero los pesos del índice se mueven con los precios y
#      mi cartera fija los pesos finales
import numpy as np

rng = np.random.default_rng(7)
M, T = 200, 484                # número de acciones, días hábiles (unos 2 años)
common = rng.normal(0, 0.012, T)
own = rng.normal(0, 0.020, (T, M))
R = common[:, None] + own      # rendimientos diarios sintéticos
NS = [10, 20, 30, 50, 75, 100, 125, 150, 175, 200]

def te(a, b):
    return (a - b).std(ddof=1) * np.sqrt(252) * 100

def fit(v):                    # el aFit de la pantalla: media de te·√N
    a = np.mean([x * np.sqrt(n) for x, n in zip(v, NS)])
    return a, [a / np.sqrt(n) for n in NS]

# A) índice equiponderado, N acciones al azar. media de 200 sorteos
eq = R.mean(axis=1); A = []
for n in NS:
    pick = [rng.choice(M, n, replace=False) for _ in range(200)]
    A.append(np.mean([te(R[:, k].mean(axis=1), eq) for k in pick]))

# B) pesos concentrados: el peso final es una potencia del puesto. las N mayores
w = (np.arange(1, M + 1) ** -1.35); w /= w.sum()
idx_fixed = R @ w
top = lambda n: R[:, :n] @ (w[:n] / w[:n].sum())
B = [te(top(n), idx_fixed) for n in NS]

# C) el índice mantiene acciones fijas (los pesos se mueven), yo fijo los pesos finales
level = np.cumprod(1 + R, axis=0)
sh = w / level[-1]
v = np.r_[sh.sum(), level @ sh]
idx_float = v[1:] / v[:-1] - 1
C = [te(top(n), idx_float) for n in NS]

print(f"índice sintético: 2 mayores {w[:2].sum() * 100:.1f}%,",
      f"número efectivo de acciones {1 / (w ** 2).sum():.1f}")
fa, fb, fc = fit(A), fit(B), fit(C)
print("  N | A calc.  a/√N | B calc.  a/√N | C calc.  a/√N")
for i, n in enumerate(NS):
    print(f"{n:>3}", *(f"| {x[i]:>7.2f} {y[1][i]:>5.2f}"
                      for x, y in ((A, fa), (B, fb), (C, fc))))
print(f"a: A {fa[0]:.1f}, B {fb[0]:.1f}, C {fc[0]:.1f}")
own_te = 0.020 * np.sqrt(252) * 100
th = [own_te * np.sqrt(1 / n - 1 / M) for n in (10, 100)]
print("teoría para A, σ√252·√(1/N−1/M):",
      f"N=10 {th[0]:.2f}, N=100 {th[1]:.2f}")
print(f"con las 200: A {A[-1]:.2f}, B {B[-1]:.2f},",
      f"C {C[-1]:.2f}")
