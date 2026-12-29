# Chapter 12: instead of adding the tax edge as a constant (xDi), derive it from 'realized loss x rate' and carry the lowered cost basis to the end.
# Synthetic inputs only (price return 6%, dividend 1.5%, 15 years, fees at screen defaults). Not real performance.
def run(rl, rc, h, fade=0.0, Y=15, r=.06, d=.015, td=.15, fee=.002, const=None):
    """Each year realize h of the value as a loss, cut tax by rl and reinvest. The cost basis falls by the realized loss."""
    val = basis = 1.0
    for y in range(Y):
        dist = val * d; tax = dist * td; g = val * (r + d - fee + (const or 0))
        loss = 0 if const is not None else val * h * (1 - fade) ** y
        val += g - tax + loss * rl
        basis += dist - tax - loss + loss * rl  # saved tax goes back in as new cost basis
    return val - max(0, val - basis) * rc

def equal_const(target, rc, Y=15):
    """constant edge (the screen's xDi) giving the same after-tax amount"""
    lo, hi = -.02, .05
    for _ in range(60):
        m = (lo + hi) / 2; lo, hi = (m, hi) if run(0, rc, 0, Y=Y, const=m) < target else (lo, m)
    return round(m * 100, 6) + 0

CASES = (('Korea 0/0   ', 0, 0), ('Abroad 22/22', .22, .22), ('US 32/20    ', .32, .20))
print("yearly constant edge giving the same after-tax amount (xDi units), 15y")
print(f"{'rates':<11}{'loss 5%/yr':>10}{'shrinks 30%/yr':>15}")
for nm, rl, rc in CASES:
    print(f"{nm}{equal_const(run(rl, rc, .05), rc):>10.2f}%{equal_const(run(rl, rc, .05, .30), rc):>15.2f}%")
print("\nis after-tax above the index ETF (fee 0.05%)? (shrinking case)")
for nm, rl, rc in CASES:
    print(f"{nm}{(run(rl, rc, .05, .30) / run(0, rc, 0, fee=.0005) - 1)*100:>+10.2f}%")
print("\nchanging the horizon (shrinking case)")
for nm, rl, rc in CASES:
    print(nm, "  ".join(f"{Y}y {equal_const(run(rl, rc, .05, .30, Y=Y), rc, Y):.2f}%" for Y in (5, 15, 30)))
