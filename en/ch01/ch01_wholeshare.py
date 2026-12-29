# Chapter 1: rerun in Python the screen's 'deviation from target when buying whole shares only' (kr_screens5.js:222).
# Use the top-100 table D.top (won close ÷ 1350 = dollar price), and follow, with the same formula, where the
# player (_rp) moves the account size slider when it first draws (kr_screens5.js:211, 224-225).
import os, sys, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch01/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load_js(p):
    s = p.read_text(encoding="utf-8"); s = s[s.index("=") + 1:].rstrip().rstrip(";")
    return json.loads(s.replace("NaN", "null"))
D = load_js(ROOT / "src_kr" / "data.js")

def krw(usd):  # same conversion as usd() on the screen, shown in millions (M) or billions (B) of won
    v = usd * 1350
    return f"KRW {v / 1e9:.3f}B" if v >= 1e9 else f"KRW {v / 1e6:,.2f}M"

def hw(slider, n_i):
    """Same formula as kr_screens5.js:222. Returns: account ($), deviation, leftover cash ($), stocks at 0 shares"""
    b = D["by_N"][n_i]; a = round(math.exp(slider))
    T = D["top"][:min(100, b["N"])]; sw = sum(t["w"] for t in T)
    held = dev = 0.0; zero = 0
    for t in T:
        sh = math.floor(a * t["w"] / sw / t["px"])
        held += sh * t["px"]; dev += abs(t["w"] / sw - sh * t["px"] / a); zero += sh == 0
    return a, (dev + (a - held) / a) / 2, a - held, zero

# 1) Slider value when the player first draws: min 8.5, max 13.7, step 0.05, 20 positions
mn, mx, st, steps, v0 = 8.5, 13.7, 0.05, 20, 10.3
start = round((v0 - mn) / (mx - mn) * (steps - 1))
snap = mn + round((mx - mn) * start / (steps - 1) / st) * st
print(f"HTML default {v0} → playback position {start}/{steps - 1} → slider {snap:.2f}")

# 2) Both values at the default N=50 (value=3)
for s in (v0, round(snap, 2)):
    a, dev, cash, zero = hw(s, 3)
    print(f"  slider {s:.2f}: account ${a:,} = {krw(a)}, deviation {dev * 100:.1f}% ({dev * 100:.2f}%)")

# 3) Vary account size and number of stocks
print(f"\n{'slider':>6} {'account':>11} {'N':>4} {'deviation':>9} {'cash left':>11} {'at 0':>5}")
for s, i in ((9.9, 3), (10.4, 1), (10.4, 3), (10.4, 5), (11.0, 3), (12.0, 3), (13.7, 3)):
    a, dev, cash, zero = hw(s, i)
    print(f"{s:>8.2f} {krw(a):>11} {D['by_N'][i]['N']:>4} {dev * 100:>8.2f}% {krw(cash):>11} {zero:>5}")

# 4) The five stocks with the highest share price (multiplied back into won)
big = sorted(D["top"][:50], key=lambda t: -t["px"])[:5]
print("\nfive highest share prices among the top 50:", ", ".join(f"KRW {t['px'] * 1350:,.0f}" for t in big))
print(f"cost of one share of each of the top 50: {krw(sum(t['px'] for t in D['top'][:50]))}")
