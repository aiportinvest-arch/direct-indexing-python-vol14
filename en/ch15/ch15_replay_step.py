# Chapter 15: does the input playback player change the starting value when a screen opens? Read the sweep list and slider definitions and compute the value after opening.
import os, sys, re, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch15/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
rnd = lambda x: math.floor(x + 0.5)  # JS Math.round
s5 = (ROOT / "assets/kr_screens5.js").read_text(encoding="utf-8")
code = "".join((ROOT / "assets" / f"kr_screens{k}.js").read_text(encoding="utf-8") for k in ("", "2", "3", "4", "5")) + (ROOT / "src/index.html").read_text(encoding="utf-8")
lst = re.search(r"\n(\[\[3,'tR',26\].*?\])\.forEach\(\(\[id,sid,n,k\]\)", s5).group(1)
jobs = [(int(a), b, int(c)) for a, b, c in re.findall(r"\[(\d+),'(\w+)',(\d+)", lst)]

def spec(sid):  # slider definition: written as a tag, or as an array (screen 24)
    m = re.search(rf'<input type="range" id="{sid}"([^>]*)>', code)
    if m: g = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))); return [float(g.get(k, 1)) for k in ("min", "max", "step", "value")]
    return [float(x) for x in re.search(rf"'{sid}',([\d.]+),([\d.]+),([\d.]+),([\d.]+)\]", code).groups()]

print("screen slider range/step   start steps  slot  after")
moved = []
for scr, sid, steps in jobs:
    lo, hi, st, v = spec(sid)
    i = rnd((v - lo) / (hi - lo) * (steps - 1))  # _sw: the step closest to the starting value
    new = lo + rnd((hi - lo) * i / (steps - 1) / st) * st  # _rp set(): move the slider to that step's value
    if abs(new - v) > 1e-9: moved.append((scr, sid, v, new))
    print(f"{scr:>4} {sid:5} {lo:g}~{hi:g} / {st:g}".ljust(26) + f"{v:>6g} {steps:>4} {i:>4} {new:>6g} {'*' if moved and moved[-1][1] == sid else ''}")
print(f"\nscreens whose value moves just by opening: {len(moved)} of {len(jobs)}\n ", [f"screen {a} {b} {c:g}→{d:g}" for a, b, c, d in moved])

def exact_steps(lo, hi, st, v):  # smallest step count (10 or more) that passes exactly through the starting value
    for n in range(10, 400):
        if any(abs(lo + rnd((hi - lo) * i / (n - 1) / st) * st - v) < 1e-9 and i == rnd((v - lo) / (hi - lo) * (n - 1)) for i in range(n)): return n
print("smallest step count at which the stock-count slider (5-50) passes exactly through 10:", exact_steps(5, 50, 1, 10))
