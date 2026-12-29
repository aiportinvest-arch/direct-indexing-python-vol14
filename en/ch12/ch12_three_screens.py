# Chapter 12: port the formulas of 'edge vanishes after costs', three approaches and after-tax scenario to Python; run starting values and chip rates.
# None of the three screens reads batch data, so this runs without the site source.
FX = 1350

def won(x, sign=False):
    v = abs(x) * FX; s = f"KRW {v/1e9:.3f}B" if v >= 1e9 else f"KRW {v/1e6:,.2f}M"
    return ("-" if x < 0 else "+" if sign else "") + s

def net(a, p, f, e):  # assets/kr_screens.js:115
    """tax edge, pre-tax gap, provider fee, index ETF fee (all % a year) -> net edge, breakeven fee"""
    return a + p - f + e, a + p + e

def three(A=200000, Y=10, M=7, e1=.05, e2=.6, x=0, e3=.2, t=.3, d=.1):  # src/index.html:230-232
    cost = {"Index ETF": -e1, "Active ETF": x - e2, "Direct": -e3 + t - d}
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
print(f"edge vanishes after costs: net edge {n:+.2f}%, breakeven fee {be:+.2f}%")
print("  breakeven fee by pre-tax gap (ETF fee 0.05%)")
print("  pretax gap  edge 0.4%   edge 0.8%   edge 1.2%")
for p in (0, -.25, -.5, -1):
    print(f"  {p:>7.2f}%" + "".join(f"{net(a, p, 0, .05)[1]:>+11.2f}%" for a in (.4, .8, 1.2)))

print("\nthree approaches, starting values (KRW 270M, 10y, 7%/yr)")
R = three(); base = R["Index ETF"][1]
for k, (c, v) in R.items(): print(f"  {k}: {round(c, 9) + 0:+.2f}%p/yr → {won(v)} (vs index {won(v - base, True)})")
v = three(t=.4)["Direct"]; print(f"  with tax gain 0.4 only, Direct {v[0]:+.2f}%p → {won(v[1] - base, True)}")

print("\nafter-tax scenario (KRW 270M, 15y): Direct - index ETF")
print(f"  {'long-term rate':<16}{'edge 0.4%':>13}{'edge 0%':>13}{'index ETF':>13}")
for nm, tl in (('0% (domestic)', 0), ('20% (US chip)', 20), ('22% (abroad)', 22)):
    i, _, c = after_tax(tl); z = after_tax(tl, adv=0)[2]
    print(f"  {nm:<16}{won(c - i, True):>13}{won(z - i, True):>13}{won(i):>13}")
i, b, c = after_tax(22); print(f"  at 22%: Active {won(b)} ({won(b - i, True)}), Direct {won(c)}")

print("\ntax edge at which the two after-tax amounts are equal (bisection)")
for tl in (0, 22):
    out = []
    for Y in (5, 15, 30):
        lo, hi = 0., 2.
        for _ in range(60):
            m = (lo + hi) / 2; i, _, c = after_tax(tl, adv=m, Y=Y); lo, hi = (m, hi) if c < i else (lo, m)
        out.append(f"{Y}y {m:.3f}%")
    print(f"  long-term rate {tl:>2}%: " + ", ".join(out))
