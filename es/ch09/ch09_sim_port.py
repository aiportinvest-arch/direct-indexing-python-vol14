# Capítulo 9: pasar a Python la simulación sim() de venta por pérdidas de la pantalla.
# Mercado sintético hecho con números aleatorios, no es rendimiento real.
# Los montos se calculan en dólares y se escriben en wones (por 1,350).
import math

U32 = 0xFFFFFFFF

def rng(a):               # el rng() de la pantalla: misma aritmética entera de 32 bits
    a &= U32
    def draw():
        nonlocal a
        a = (a + 0x6D2B79F5) & U32
        t = ((a ^ a >> 15) * (1 | a)) & U32
        t = ((t + (((t ^ t >> 7) * (61 | t)) & U32)) & U32) ^ t
        return (t ^ t >> 14) / 4294967296
    return draw

def gauss(r):             # transformación de Box-Muller
    u = 0
    while not u: u = r()
    v = r()
    return math.sqrt(-2 * math.log(u)) * math.cos(6.283185307 * v)

def sim(A=200000, Y=8, thr=5, rl=22, rc=22, bp=5,
        mv=16, iv=25, mu=7, seed=7, wash=True):
    thr, rl, rc, cb = thr / 100, rl / 100, rc / 100, bp / 1e4
    n, r, year = 60, rng(seed * 9973), math.sqrt(12)
    m_, sm, si = mu / 100 / 12, mv / 100 / year, iv / 100 / year
    sh, basis, px = [A / n / 100] * n, [100.0] * n, [100.0] * n
    sub, sv = [0] * n, [0.0] * n
    cum = cost = 0.0; sells = 0; path = []
    for _ in range(Y * 12):
        mk = m_ + sm * gauss(r)           # rendimiento del mercado de este mes
        for i in range(n):
            px[i] *= 1 + mk + si * gauss(r) * 0.9
            if sub[i] > 0:                # sustituto: solo sigue al mercado
                sv[i] *= 1 + mk; sub[i] -= 1
                if sub[i] == 0:
                    sh[i], basis[i] = sv[i] / px[i], px[i]
                    sv[i] = 0.0
        before = cum
        for i in range(n):
            if sub[i] or sh[i] <= 0: continue
            if px[i] / basis[i] - 1 <= -thr:
                got = sh[i] * px[i]
                cost += got * cb * 2; sells += 1
                if wash:
                    cum += (basis[i] - px[i]) * sh[i]
                    sv[i], sub[i], sh[i] = got, 1, 0
        path.append(cum - before)         # pérdida realizada de cada mes
    return dict(loss=cum, tax=cum * rl, later=cum * rc,
                cost=cost, net=cum * rl - cum * rc - cost,
                sells=sells, path=path)

def won(x):               # el krwFmt de la pantalla
    v = abs(x) * 1350; s = "-" if x < 0 else ""
    v = abs(x) * 1350; s = "-" if x < 0 else ""
    big = f"KRW {v / 1e9:.3f}B"
    return s + (big if v >= 1e9 else f"KRW {v / 1e6:,.2f}M")

if __name__ == "__main__":
    print(" tasas      ahorrado   posterior       costo efecto neto")
    for rl, rc in ((0, 0), (22, 22), (32, 20), (30, 20)):
        o = sim(rl=rl, rc=rc)
        cells = [won(o[k]) for k in ("tax", "later", "cost", "net")]
        print(f" {rl:>2}%/{rc:>2}%", *(f"{c:>11}" for c in cells))
            
    o = sim()
    print(f"pérdida realizada en las cuatro filas {won(o['loss'])}, {o['sells']} ventas")
    print("pérdida realizada por año (millones de wones):", ", ".join(
        won(sum(o["path"][k:k + 12]))[4:-1] for k in range(0, 96, 12)))
    print("\ncambiando solo la semilla (22%/22%)")
    for s in range(7, 13):
        o = sim(seed=s)
        print(f"  semilla {s:>2}: {o['sells']:>3} ventas, pérdida",
              f"{won(o['loss'])}, efecto neto {won(o['net'])}")
    o = sim(wash=False)
    print(f"\nignorando la regla: condición de venta cumplida {o['sells']:,} veces, pérdida",
          f"{won(o['loss'])},\n  costo de operación {won(o['cost'])},",
          f"efecto neto {won(o['net'])}")
