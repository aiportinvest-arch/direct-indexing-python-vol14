# Chapter 14: recompute the whole-share rounding of the by-account-size screen (23) from stored weights and prices (D.top), then enlarge the account.
import os, sys, re, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch14/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads(re.search(r"const D=(\{.*\});", (ROOT / "src_kr/data.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350
def won(v): return f"KRW {v / 1e6:,.0f}M" if v >= 1e8 else f"KRW {v / 1e6:,.2f}M"

def whole(a, N):  # same formula as kr_screens.js:119
    T = D["top"][:N]; sw = sum(t["w"] for t in T); held = dev = 0; zero = []
    for t in T:
        sh = math.floor(a * t["w"] / sw / t["px"]); v = sh * t["px"]
        held += v; dev += abs(t["w"] / sw - v / a)
        if sh == 0: zero.append(t)
    cash = a - held
    return (dev + cash / a) / 2, cash, zero

print(f"data as of {D['asof']} · top {len(D['top'])} by weight · prices are won closing prices ÷ {FX}")
a = round(math.exp(10.3)); dev, cash, zero = whole(a, 50)
print(f"starting value: slider 10.3 → exp = ${a:,} = {won(a * FX)}, 50 stocks")
print(f"  target deviation {dev * 100:.1f}% · leftover cash {won(cash * FX)} · stocks that cannot be bought {len(zero)}")
print(f"  deviation minus cash share = {abs(dev - cash / a):.2e}  (rounding down only, so they are equal)")
sw = sum(t["w"] for t in D["top"][:50])
NAMES = {"삼성전기": "Samsung Electro-Mechanics", "한화에어로스페이스": "Hanwha Aerospace", "SK": "SK"}
print("  three unbuyable stocks with the largest target amounts:")
for t in sorted(zero, key=lambda t: -t["w"])[:3]:
    print(f"    {NAMES.get(t['t'], t['t'])}: target KRW {a * t['w'] / sw * FX:,.0f} < 1 share KRW {t['px'] * FX:,.0f}")

print("\nenlarging the account (50 stocks)")
for x in (8.5, 9.5, 10.3, 11.5, 12.5, 13.7):
    A = round(math.exp(x)); d, c, z = whole(A, 50)
    print(f"  {won(A * FX):>11}  dev. {d * 100:5.1f}%  cash {won(c * FX):>9}  unbuyable {len(z):>2}")
print("\nchanging the number of stocks at KRW 40.14M")
for N in (10, 20, 30, 50, 75, 100):
    d, c, z = whole(a, N); print(f"  {N:>3} stocks  deviation {d * 100:5.1f}%  unbuyable {len(z):>2}")

def least(N, goal):  # smallest account where the deviation stays at or below goal from there on (step 0.05)
    grid = [round(8.5 + 0.05 * k, 2) for k in range(105)]
    bad = [x for x in grid if whole(round(math.exp(x)), N)[0] > goal]
    return won(round(math.exp(max(bad) + 0.05)) * FX) if bad and max(bad) < 13.65 else "out of range"
print("\naccount that keeps the deviation below 5%")
for N in (10, 30, 50, 100): print(f"  {N:>3} stocks: {least(N, 0.05)}")
