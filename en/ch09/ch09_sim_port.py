# Chapter 9: port the screen's tax-loss harvesting simulation sim() to Python.
# A synthetic market made from random numbers, not real performance.
# Amounts are computed in dollars and written in won (times 1,350).
import math

U32 = 0xFFFFFFFF

def rng(a):               # the screen's rng(): same 32-bit integer arithmetic
    a &= U32
    def draw():
        nonlocal a
        a = (a + 0x6D2B79F5) & U32
        t = ((a ^ a >> 15) * (1 | a)) & U32
        t = ((t + (((t ^ t >> 7) * (61 | t)) & U32)) & U32) ^ t
        return (t ^ t >> 14) / 4294967296
    return draw

def gauss(r):             # Box-Muller transform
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
        mk = m_ + sm * gauss(r)           # this month's market return
        for i in range(n):
            px[i] *= 1 + mk + si * gauss(r) * 0.9
            if sub[i] > 0:                # substitute held: follows the market only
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
        path.append(cum - before)         # realized loss in each month
    return dict(loss=cum, tax=cum * rl, later=cum * rc,
                cost=cost, net=cum * rl - cum * rc - cost,
                sells=sells, path=path)

def won(x):               # the screen's krwFmt
    v = abs(x) * 1350; s = "-" if x < 0 else ""
    v = abs(x) * 1350; s = "-" if x < 0 else ""
    big = f"KRW {v / 1e9:.3f}B"
    return s + (big if v >= 1e9 else f"KRW {v / 1e6:,.2f}M")

if __name__ == "__main__":
    print(" rates     tax saved   tax later        cost  net effect")
    for rl, rc in ((0, 0), (22, 22), (32, 20), (30, 20)):
        o = sim(rl=rl, rc=rc)
        cells = [won(o[k]) for k in ("tax", "later", "cost", "net")]
        print(f" {rl:>2}%/{rc:>2}%", *(f"{c:>11}" for c in cells))
            
    o = sim()
    print(f"realized loss in all four rows {won(o['loss'])}, {o['sells']} sales")
    print("realized loss by year (KRW millions):", ", ".join(
        won(sum(o["path"][k:k + 12]))[4:-1] for k in range(0, 96, 12)))
    print("\nchanging only the seed (22%/22%)")
    for s in range(7, 13):
        o = sim(seed=s)
        print(f"  seed {s:>2}: {o['sells']:>3} sales, loss",
              f"{won(o['loss'])}, net effect {won(o['net'])}")
    o = sim(wash=False)
    print(f"\nignoring the rule: sale condition met {o['sells']:,} times, loss",
          f"{won(o['loss'])},\n  trading cost {won(o['cost'])},",
          f"net effect {won(o['net'])}")
