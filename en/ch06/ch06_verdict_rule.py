# Chapter 6: redo the verdicts from the stored Sharpe and win rate, and count the margin to the boundary and the sensitivity to thresholds.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch06/out/."); sys.exit(2)
t = (Path(os.environ["AIPORT_ROOT"]) / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
base = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200")
R = [x for x in P["etf5y"] if x["sym"] != "KODEX 200"]

def verdict(x, s=0.10, w=0.60):
    d = x["sharpe"] - base["sharpe"]
    if d >= s and x["win"] >= w: return "우위"
    if d <= -s and x["win"] <= round(1 - w, 10): return "열위"
    return "구분 안 됨"

same = sum(x["verdict"].startswith(verdict(x)) for x in R)
L = {'우위': 'outperform', '열위': 'underperform', '구분 안 됨': 'indistinct'}; print(f"rows equal to the stored verdict: {same} / {len(R)}")
print("\nSharpe diff  win   verdict       ETF")
for x in sorted(R, key=lambda x: -x["d_sharpe"]):
    print(f"  {x['d_sharpe']:+.3f}  {x['win']*100:5.1f}%  {L[verdict(x)]:<12}  {x['sym']}")

print("\n[ETFs meeting only one condition]")
for x in R:
    a, b = x["d_sharpe"] >= .1, x["win"] >= .6; c, d = x["d_sharpe"] <= -.1, x["win"] <= .4
    if a != b: print(f"  outperform side: {'Sharpe only' if a else 'win rate only'}  {x['sym']}")
    if c != d: print(f"  underperform side: {'Sharpe only' if c else 'win rate only'}  {x['sym']}")

print("\n[Thresholds] Sharpe / win rate → outperform · indistinct · underperform")
for s, w in ((.10, .60), (.05, .55), (.15, .65), (.10, .50), (.10, .70), (.0, .60), (.0, .50)):
    v = [verdict(x, s, w) for x in R]; tag = "  ← registered" if (s, w) == (.10, .60) else ""
    print(f"  ±{s:.2f} / {w*100:.0f}%·{(1-w)*100:.0f}% → {v.count('우위')} · {v.count('구분 안 됨')} · {v.count('열위')}{tag}")
up0 = [x["sym"] for x in R if verdict(x, 0, .6) == "우위"]
print("  outperform at ±0.00 / 60%:", ", ".join(up0))

# cells of the whole slider range (Sharpe 0–0.30, win rate 50–80%) that give the same counts as registered
grid = [(s / 100, w / 100) for s in range(31) for w in range(50, 81)]
cnt = lambda s, w: tuple(sum(verdict(x, s, w) == k for x in R) for k in ("우위", "열위"))
hit = [g for g in grid if cnt(*g) == (3, 2)]
print(f"\nof {len(grid)} slider cells, cells with 3 outperform and 2 underperform: {len(hit)} ({len(hit)/len(grid):.0%})")
print(f"  Sharpe in those cells {min(h[0] for h in hit):.2f}~{max(h[0] for h in hit):.2f}, win rate {min(h[1] for h in hit)*100:.0f}~{max(h[1] for h in hit)*100:.0f}%")
own = {x["sym"]: verdict(x) for x in R}
same_set = [g for g in hit if all(verdict(x, *g) == own[x["sym"]] for x in R)]
print(f"  of these, cells with the same ETF names too: {len(same_set)}, Sharpe {min(h[0] for h in same_set):.2f}~{max(h[0] for h in same_set):.2f}, win rate {min(h[1] for h in same_set)*100:.0f}~{max(h[1] for h in same_set)*100:.0f}%")
