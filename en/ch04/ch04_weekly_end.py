# Chapter 4: recompute the ending values, the two dates and the 1- and 3-year tables from the stored weekly series.
import os, sys, re, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch04/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
S = P["series"]; k = S["KODEX 200"]; n = len(k["g"])

# 1) label of the last point and the actual price date
px = json.load(open(ROOT / "update/pipeline_kr/cache_kr/etf_prices.json", encoding="utf-8"))["069500"]["px"]
print(f"weekly points {n}, labels {k['d'][0]} ~ {k['d'][-1]}")
print(f"last date in raw prices {max(px)}, screen as-of date {P['asof']}")

# 2) how the ending value becomes screen text: toFixed(2) → '$2.11' → KRW (2.11 × 1000)
def won(g):
    a, b = re.fullmatch(r"\$(\d+)\.(\d\d)", f"${g:.2f}").groups()
    return round(float(a + "." + b) * 1000)
print("\n[Ending value] stored value → screen text (before rounding)")
for s in ("KODEX 200", "KODEX Top10동일가중", "TIGER 로우볼", "KODEX 우량주", "KODEX 가치주", "TIME 코스피액티브"):
    g = S[s]["g"][-1]; print(f"  {g:.4f} → KRW {won(g):,} (KRW {g*1000:,.1f})  {s}")

# 3) why there are two dates: the old playback bar is fixed at max=260
src = (ROOT / "assets" / "kr_screens4.js").read_text(encoding="utf-8")
mx = int(re.search(r'id="gSc" min="2" max="(\d+)"', src).group(1))
print(f"\n[Dates] old bar max={mx} → d[{mx-1}] = {k['d'][mx-1]} (value {k['g'][mx-1]})")
print(f"       new player, last d[{n-1}] = {k['d'][n-1]} (value {k['g'][n-1]})")

# 4) 1- and 3-year tables (weekly): the Sharpe numerator differs from the 5-year table
def sd(r):
    m = sum(r) / len(r); return math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))
def calc(sym, Y):
    rf = next(x["rf"] for x in P["etf5y"] if x["sym"] == sym)
    g = S[sym]["g"]; m = min(len(g) - 1, round(52 * Y)); a = g[len(g) - 1 - m:]
    r = [a[i + 1] / a[i] - 1 for i in range(len(a) - 1)]
    cagr = (a[-1] / a[0]) ** (52 / len(r)) - 1; vol = sd(r) * math.sqrt(52)
    pk, mdd = a[0], 0.0
    for v in a: pk = max(pk, v); mdd = min(mdd, v / pk - 1)
    return cagr, vol, (cagr - rf) / vol, (sum(r) / len(r) * 52 - rf) / vol, mdd
print("\n[By period] annual return / volatility / screen Sharpe / arithmetic-mean Sharpe / drawdown")
for s in ("KODEX 200", "TIGER 로우볼", "PLUS 고배당주"):
    for Y in (1, 3, 5):
        c, v, sh, sh2, md = calc(s, Y)
        print(f"  {Y}y {c*100:5.1f}% / {v*100:4.1f}% / {sh:5.2f} / {sh2:5.2f} / {md*100:.1f}%  {s}")
    x = next(y for y in P["etf5y"] if y["sym"] == s)
    print(f"  5-year table (daily)  Sharpe {x['sharpe']:.2f}, drawdown {x['mdd']*100:.1f}%")
