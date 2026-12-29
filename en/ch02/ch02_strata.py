# Chapter 2: seat allocation of the stratified sample. Count by sector how many stocks the line labelled 'N=50' really holds.
import os, sys, json
from pathlib import Path
from collections import defaultdict

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch02/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load_js(f):
    s = (ROOT / "src_kr" / f).read_text(encoding="utf-8"); return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";").replace("NaN", "null"))
D, P = load_js("data.js"), load_js("data2.js")
C = ROOT / "update" / "pipeline_kr" / "cache_kr"
cons = json.loads((C / "constituents.json").read_text(encoding="utf-8"))["cons"]
px = json.loads((C / "prices.json").read_text(encoding="utf-8"))["px"]

# keep only stocks with at least 95% of prices in the 2-year window (thresh on line 27 of the batch)
days = sorted({d for s in px.values() for d in s}); last = days[-1]
start = f"{int(last[:4]) - 2}{last[4:]}"; win = [d for d in days if d >= start]
keep = [c for c in cons if sum(d in px[c["code"]] for d in win) >= int(len(win) * 0.95)]
have = defaultdict(int); tot = sum(c["w"] for c in keep); sw = defaultdict(float)
for c in keep: have[c["sector"]] += 1; sw[c["sector"]] += c["w"] / tot
print(f"stocks in calculation {len(keep)}, sectors {len(sw)} (n_received in the data {D['n_received']})")

NS = (20, 50, 100, 150)
print("\nseats allocated→stocks actually held")
print(f"{'sector':<8}{'weight':>7}{'names':>6}" + "".join(f"{'N=' + str(n):>8}" for n in NS))
got = {n: 0 for n in NS}; lost = {n: 0 for n in NS}
for s in sorted(sw, key=lambda s: -sw[s]):
    row = ""
    for n in NS:
        k = max(1, int(round(n * sw[s]))); real = min(k, have[s]); got[n] += real; lost[n] += k - real
        row += f"{str(k) + '→' + str(real):>8}"
    print(f"{s:<6}{sw[s] * 100:>5.1f}%{have[s]:>4}{row}")
print(f"{'total':<8}{'':>7}{sum(have.values()):>6}" + "".join(f"{got[n]:>8}" for n in NS))
print("stored n_strat:", [r["n_strat"] for r in P["repl"]], "→ recount", "matches" if [r["n_strat"] for r in P["repl"]] == [got[n] for n in NS] else "differs")
print("seats thrown away for lack of stocks:", [lost[n] for n in NS])

# compare at the same actual count: which top N should stratified N=50 (40 stocks) be compared with?
r = {x["N"]: x for x in P["repl"]}
print(f"\nrow 'N=50': top N, 50 stocks {r[50]['top']}%, stratified {r[50]['n_strat']} stocks {r[50]['strat']}%")
print(f"row 'N=150': top N, 150 stocks {r[150]['top']}%, stratified {r[150]['n_strat']} stocks {r[150]['strat']}%")
