# Chapter 9: compute separately what the screen labels 'ignoring timing differences'.
# A synthetic market, not real performance.
#  1) if tax saved is invested from the month it is received, what is the net effect?
#  2) how much does the realized loss vary across 300 seeds?
#  3) what rises and falls when the loss-sale threshold changes?
from ch09_sim_port import sim, won

def later_value(o, rl, rc, g):   # value as of the last month
    M, q = len(o["path"]), (1 + g / 100) ** (1 / 12)
    grown = sum(x * rl / 100 * q ** (M - 1 - k)   # tax saved,
                for k, x in enumerate(o["path"]))  # compounded
    return grown - o["loss"] * rc / 100 - o["cost"]

o = sim()
print("net effect by the rate earned on the saved tax")
for g in (0, 2, 4, 7):
    a, b = (won(later_value(o, *r, g)) for r in ((22, 22), (32, 20)))
    print(f"  {g}% a year: rates 22%/22% {a}, 32%/20% {b}")
lo, hi = 0.0, 7.0
for _ in range(50):
    mid = (lo + hi) / 2
    if later_value(o, 22, 22, mid) > 0: hi = mid
    else: lo = mid
print(f"rate on saved tax that covers trading cost at 22%/22%: {hi:.2f}%")
x = o["cost"] / o["loss"] * 100
print(f"ignoring timing, rate gap that covers trading cost: {x:.2f}%p")

S = sorted(sim(seed=s)["loss"] for s in range(1, 301))
at = lambda p: S[round(p * (len(S) - 1))]
print("\nrealized loss over seeds 1 to 300")
for ko, p in (("minimum", 0), ("bottom 10%", .1), ("median", .5),
              ("top 10%", .9), ("maximum", 1)):
    print(f"  {ko} {won(at(p))}")
more = sum(x > o["loss"] for x in S)
print(f"  seeds with more than seed 7's {won(o['loss'])}: {more}")

print("\naverage over seeds 1 to 100 by loss-sale threshold")
for thr in (2, 5, 10, 20):
    R = [sim(thr=thr, seed=s) for s in range(1, 101)]
    n, L, C = (sum(r[k] for r in R) / 100
               for k in ("sells", "loss", "cost"))
    print(f"  {thr:>2}%: {n:.0f} sales, loss {won(L)}, cost {won(C)},",
          f"cost/loss {C / L * 100:.2f}%")
