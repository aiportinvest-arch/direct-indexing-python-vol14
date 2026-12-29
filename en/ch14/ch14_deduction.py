# Chapter 14: check that the two overseas-stock deduction formulas (kr_panels.js:50, kr_screens5.js:118) agree, and look at the shape of the tax that selling at a loss removes. Hypothetical inputs only.
def panels(G, L):  # screen 19: net gains and losses → deduct KRW 2.5M → 22%; unit of G and L: KRW 10,000
    tx = max(0, G - L - 250); t0 = max(0, G - 250); return tx, tx * 0.22, t0 * 0.22
def korean(x):  # screen 25: net gain → deduct KRW 2.5M → 22%
    tx = max(0, x - 250); return tx, tx * 0.22

diff = sum(abs(panels(G, L)[1] - korean(max(0, G - L))[1]) > 1e-9 for G in range(0, 5001, 50) for L in range(0, 3001, 50))
print("cells where the two formulas differ:", diff, "/", 101 * 61)

print("\n(amounts in units of KRW 10,000)\n gain  loss  taxable    tax    saved  per 1 of loss")
for G, L in ((1500, 500), (1500, 0), (400, 500), (400, 150), (400, 1000), (200, 500), (5000, 3000)):
    tx, t, t0 = panels(G, L); cut = t0 - t
    print(f"{G:>5} {L:>5} {tx:>8} {t:>7.1f} {cut:>8.1f} {'' if not L else f'{cut / L:>12.3f}'}")

print("\nlosses beyond the deduction have nowhere to go that year (gain KRW 15M)")
for L in (0, 500, 1000, 1250, 1500, 3000):
    t0, t = panels(1500, L)[2], panels(1500, L)[1]; print(f"  loss KRW {L / 100:>5.1f}M → tax saved KRW {(t0 - t) / 100:.2f}M")

print("\ndifference between a KRW 2.5M and a KRW 2.7M deduction (the switching-cost screen's step)")
for G in (200, 260, 1000, 27000):
    a, b = max(0, G - 250) * 0.22, max(0, G - 270) * 0.22; print(f"  gain KRW {G / 100:>6,.1f}M: KRW {a / 100:,.3f}M / {b / 100:,.3f}M  difference KRW {(a - b) / 100:.3f}M")
