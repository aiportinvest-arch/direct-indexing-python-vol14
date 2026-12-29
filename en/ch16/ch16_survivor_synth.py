# Chapter 16: how good does it look when delisted stocks drop out? Build a synthetic market with a known answer. Unrelated to real stocks or performance.
import math, random, statistics as st

def market(seed, n=200, years=5, mu=0.06, vol=0.40, floor=0.35):
    """Weekly prices of n stocks. A stock that falls below floor times its start is delisted that week and stops trading."""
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
for seed in range(200):  # 200 synthetic markets
    M = market(seed); full = st.mean(p for p, _ in M); surv = [p for p, a in M if a]
    top = sorted(surv, reverse=True)[:len(surv) // 2]  # the half of survivors that is large today = mimics today's index members
    rows.append((1 - len(surv) / len(M), cagr(full), cagr(st.mean(surv)), cagr(st.mean(top))))
avg = [st.mean(c) for c in zip(*rows)]
print("mean of 200 synthetic markets (200 stocks, 5 years, expected return 6% a year, volatility 40% a year)")
print(f"  share delisted within 5 years             {avg[0]:.1%}")
print(f"  true return buying all 200 at the start   {avg[1]:.1%} a year")
print(f"  return seeing only the survivors          {avg[2]:.1%} a year  (survivorship bias {100 * (avg[2] - avg[1]):+.1f}%p)")
print(f"  only the larger half of those, today      {avg[3]:.1%} a year  (with look-ahead {100 * (avg[3] - avg[1]):+.1f}%p)")
print("\nsurvivorship bias also grows with volatility")
for vol in (0.20, 0.30, 0.40, 0.50):
    d = []
    for seed in range(60):
        M = market(seed, vol=vol); surv = [p for p, a in M if a]; d.append((1 - len(surv) / len(M), cagr(st.mean(surv)) - cagr(st.mean(p for p, _ in M))))
    print(f"  volatility {vol:.0%}: delisted {st.mean(x[0] for x in d):5.1%}, survivorship bias {100 * st.mean(x[1] for x in d):+.1f}%p")
