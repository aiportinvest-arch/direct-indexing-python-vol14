# Chapter 5: measure the two drawdowns (daily and weekly) again, check peak, trough and time to recover, and the end of the start-week bar.
import os, sys, json
from pathlib import Path
import pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch05/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";")); S = P["series"]
EP = json.load(open(C / "etf_prices.json", encoding="utf-8"))
SEL = json.load(open(C / "etf_selection.json", encoding="utf-8"))
code = {"KODEX 200": "069500"} | {x["name"]: x["code"] for x in SEL["chosen"]}

def daily(s):  # like metrics(), multiply from the first day that has a return
    p = pd.Series(EP[code[s]]["px"]); p.index = pd.to_datetime(p.index); p = p.sort_index()
    r = p.loc[p.index[-1] - pd.DateOffset(years=5):].pct_change(fill_method=None).iloc[1:]
    return (1 + r.dropna()).cumprod()
def deep(c):  # drawdown, peak date, trough date
    dd = c / c.cummax() - 1; low = dd.idxmin(); return float(dd.min()), c.loc[:low].idxmax(), low

saved = {x["sym"]: x for x in P["etf5y"]}
print("daily  weekly   peak → trough (daily)  ETF")
err = 0.0
for s in ("KODEX 200", "TIGER 로우볼", "PLUS 고배당주", "TIME 코스피액티브", "MIDAS 코스피액티브", "KODEX 모멘텀주"):
    a, pk, lo = deep(daily(s)); w = pd.Series(S[s]["g"], index=S[s]["d"]); b, _, _ = deep(w)
    print(f"{a*100:5.1f}% {b*100:5.1f}%  {pk:%y-%m-%d} → {lo:%y-%m-%d}  {s}")
    err = max(err, abs(a - saved[s]["mdd"]), abs(b - min(S[s]["dd"])))
print(f"largest difference from stored values (daily mdd, weekly dd): {err:.1e}")

print("\n[Time under water] the two longest spans below a previous peak (calendar days)")
for s in ("KODEX 200", "TIGER 로우볼", "PLUS 고배당주"):
    c = daily(s); top = c.cummax(); runs = []; start = None
    for d, under in (c < top).items():
        if under and start is None: start = c.loc[:d].index[-2]  # date of the last peak
        if not under and start is not None: runs.append((start, d, "recovered")); start = None
    if start is not None: runs.append((start, c.index[-1], "not recovered"))
    for a, z, st in sorted(runs, key=lambda x: x[0] - x[1])[:2]:
        dep = float((c.loc[a:z] / c.loc[a] - 1).min())
        print(f"  {s:<9} {a:%y-%m-%d} ~ {z:%y-%m-%d} {(z-a).days:4d} d {dep*100:6.1f}% {st}")

print("\n[Start-week bar] its end is max = number of points − 27")
k = S["KODEX 200"]; last = len(k["g"]) - 27
def from_week(s, f):
    pk = m = 0.0
    for v in S[s]["g"][f:]: pk = max(pk, v); m = max(m, 1 - v / pk)
    return m
for f in (0, 104, 208, last, k["d"].index("2026-06-26"), k["d"].index("2026-08-07")):
    mark = "" if f <= last else "  (beyond the bar)"
    print(f"  {f:3d} {k['d'][f]}  benchmark {-from_week('KODEX 200', f)*100:.1f}%  low vol {-from_week('TIGER 로우볼', f)*100:.1f}%{mark}")
top = max(range(len(k["g"])), key=lambda i: k["g"][i])
print(f"  last bar position {last}({k['d'][last]}), weekly peak position {top}({k['d'][top]})")
