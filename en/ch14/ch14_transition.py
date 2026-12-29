# Chapter 14: port the formula of the switching-cost screen (26), run it with the stored preset values, and see how slider step, discounting and years change the conclusion.
import os, sys, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch14/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
p = (ROOT / "assets/kr_panels.js").read_text(encoding="utf-8")
FX = 1350
won = lambda v: f"${v * FX / FX:,.0f}"  # amounts are kept in dollars, as on screen

def slider(i):  # <input type="range" id=... min max step value>
    t = re.search(rf'<input type="range" id="{i}"([^>]*)>', s).group(1)
    g = dict(re.findall(r'(\w+)="([^"]*)"', t)); return {k: float(g.get(k, 1)) for k in ("min", "max", "step", "value")}
def snap(v, sl):  # the browser snaps a value to (min + step × k)
    k = int((v - sl["min"]) / sl["step"] + 0.5); return min(sl["max"], max(sl["min"], sl["min"] + k * sl["step"]))
def tax(V, B, t, Y, r, E):  # kr_screens.js:137
    lump = max(0, max(0, V - B) - E) * t; rem, remB, per = V, B, []
    for y in range(Y):
        f = 1 / (Y - y); sell = rem * f; g = max(0, sell - remB * f); per.append(max(0, g - E) * t)
        remB *= 1 - f; rem = (rem - sell) * (1 + r)
    return lump, per

V, B, Y, r = (slider(i)["value"] for i in ("zV", "zB", "zY", "zR")); Y = int(Y); r /= 100
zE = slider("zE"); print(f"starting values: value {won(V)}, cost basis {won(B)}, {Y} years, {r:.0%} a year")
print(f"step of the tax-free allowance slider: ${zE['step']:,.0f}")
for k, name in (("dom", "Korean minority holder"), ("kr", "overseas stocks"), ("us", "US resident")):
    m = re.search(rf"{k}: \{{ n: .*?26: \{{ zT: (\d+), zE: (\d+) \}}", p); T, E0 = int(m[1]), int(m[2]); E = snap(E0, zE)
    lump, per = tax(V, B, T / 100, Y, r, E)
    print(f"  {name}: rate {T}% · chip ${E0:,} → slider ${E:,.0f} ({won(E)})")
    print(f"    at once {won(lump)} · spread {won(sum(per))} · by year {[int(x + 0.5) for x in per]}")

print(f"\nKRW 2.5M = ${250e4 / FX:,.0f}\n  tax when moving at once: {won(tax(V, B, .22, Y, r, 250e4 / FX)[0])} with KRW 2.5M, {won(tax(V, B, .22, Y, r, 2000)[0])} with the slider value KRW 2.7M")
print("\nspread-out tax discounted to today (overseas stocks, 22%)")
lump, per = tax(V, B, .22, Y, r, 2000)
for d in (0, .03, .06, .08, .10):
    pv = sum(x / (1 + d) ** y for y, x in enumerate(per)); print(f"  discount rate {d:4.0%}: {won(pv)}  versus at once {won(pv - lump) if pv >= lump else '-' + won(lump - pv)}")
print("\nwith a 0% annual return only the effect of using the allowance several times remains")
for y in (2, 4, 10):
    l, q = tax(V, B, .22, y, 0, 2000); print(f"  {y:>2} years: {won(sum(q))}  ({won(l - sum(q))} less than at once)")

def end_wealth(split):  # moved money also grows at r; sell everything in year 4 and compare after-tax amounts
    n = Y if split else 1; rem, remB, new, basis = V, B, 0.0, 0.0
    for y in range(Y):
        if y < n:
            f = 1 / (n - y); sell = rem * f; g = max(0, sell - remB * f); x = max(0, g - 2000) * .22
            new += sell - x; basis += sell - x; remB *= 1 - f; rem -= sell
        if y < Y - 1: rem *= 1 + r; new *= 1 + r
    left = 0 if split else 2000  # the spread-out side has already used its year-4 allowance
    return new - max(0, new - basis - left) * .22
a, b = end_wealth(False), end_wealth(True)
print(f"\nmoney in hand if everything is sold in year 4\n  at once {won(a)} · spread {won(b)} · difference {won(b - a)}")
