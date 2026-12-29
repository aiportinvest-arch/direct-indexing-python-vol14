# Chapter 4: how much does the ending value depend on the starting week? Keep the end and move only the start by 26 weeks.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch04/out/."); sys.exit(2)
t = (Path(os.environ["AIPORT_ROOT"]) / "src_kr" / "data2.js").read_text(encoding="utf-8")
S = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["series"]
B, D = "KODEX 200", S["KODEX 200"]["d"]
at = {s: dict(zip(v["d"], v["g"])) for s, v in S.items()}      # match by date (not by position)
end = D[-1]

print("start week  KODEX 200     low vol   ETFs above KODEX 200")
for i in range(0, len(D) - 13, 26):
    d = D[i]; grow = {s: at[s][end] / at[s][d] for s in S if d in at[s]}
    won = sum(v > grow[B] for s, v in grow.items() if s != B)
    print(f"{d}   KRW {grow[B]*1000:6,.0f}  KRW {grow['TIGER 로우볼']*1000:6,.0f}   {won:2d} / {len(grow) - 1}")

# counting every starting week
cnt = sum(at["TIGER 로우볼"][end] / at["TIGER 로우볼"][d] > at[B][end] / at[B][d] for d in D[:-1])
print(f"\nof {len(D) - 1} starting weeks, low vol ends higher in: {cnt} ({cnt / (len(D) - 1):.0%})")
ahead = [d for d in D if at["TIGER 로우볼"][d] > at[B][d]]
print(f"started together on 2021-11-26, weeks with the low-vol line on top: {len(ahead)}, the last one {ahead[-1]}")
