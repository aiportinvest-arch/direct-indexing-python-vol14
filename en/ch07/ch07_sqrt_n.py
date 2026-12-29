# Chapter 7: when is the a/√N curve right and when is it wrong?
# Checked on a synthetic market (not real data). 200 stocks,
# daily return = common factor + stock-specific factor, fixed seed.
#  A: equal-weight index, N random stocks in equal amounts
#  B: concentrated index, N largest in order (same rule as the screen)
#  C: as B, but the index weights move with prices and
#      my portfolio fixes the final weights
import numpy as np

rng = np.random.default_rng(7)
M, T = 200, 484                # number of stocks, trading days (about 2 years)
common = rng.normal(0, 0.012, T)
own = rng.normal(0, 0.020, (T, M))
R = common[:, None] + own      # synthetic daily returns
NS = [10, 20, 30, 50, 75, 100, 125, 150, 175, 200]

def te(a, b):
    return (a - b).std(ddof=1) * np.sqrt(252) * 100

def fit(v):                    # the screen's aFit: mean of te·√N
    a = np.mean([x * np.sqrt(n) for x, n in zip(v, NS)])
    return a, [a / np.sqrt(n) for n in NS]

# A) equal-weight index, N random stocks. average of 200 draws
eq = R.mean(axis=1); A = []
for n in NS:
    pick = [rng.choice(M, n, replace=False) for _ in range(200)]
    A.append(np.mean([te(R[:, k].mean(axis=1), eq) for k in pick]))

# B) concentrated weights: final weight is a power of rank. N largest
w = (np.arange(1, M + 1) ** -1.35); w /= w.sum()
idx_fixed = R @ w
top = lambda n: R[:, :n] @ (w[:n] / w[:n].sum())
B = [te(top(n), idx_fixed) for n in NS]

# C) the index holds fixed shares (weights move), I fix the final weights
level = np.cumprod(1 + R, axis=0)
sh = w / level[-1]
v = np.r_[sh.sum(), level @ sh]
idx_float = v[1:] / v[:-1] - 1
C = [te(top(n), idx_float) for n in NS]

print(f"synthetic index: top 2 stocks {w[:2].sum() * 100:.1f}%,",
      f"effective number of stocks {1 / (w ** 2).sum():.1f}")
fa, fb, fc = fit(A), fit(B), fit(C)
print("  N | A calc   a/√N | B calc   a/√N | C calc   a/√N")
for i, n in enumerate(NS):
    print(f"{n:>3}", *(f"| {x[i]:>7.2f} {y[1][i]:>5.2f}"
                      for x, y in ((A, fa), (B, fb), (C, fc))))
print(f"a: A {fa[0]:.1f}, B {fb[0]:.1f}, C {fc[0]:.1f}")
own_te = 0.020 * np.sqrt(252) * 100
th = [own_te * np.sqrt(1 / n - 1 / M) for n in (10, 100)]
print("theory for A, σ√252·√(1/N−1/M):",
      f"N=10 {th[0]:.2f}, N=100 {th[1]:.2f}")
print(f"holding all 200: A {A[-1]:.2f}, B {B[-1]:.2f},",
      f"C {C[-1]:.2f}")
