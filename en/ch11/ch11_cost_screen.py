# Chapter 11: recompute the cards and table of the rebalancing-cost screen, and match the trade size recovered by dividing by 5bp with the engine record.
import os, sys, json, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch11/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
P = json.loads(re.search(r"const P=(\{.*\});", (ROOT / "assets" / "kr_data2.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350; won = lambda x: f"KRW {x*FX/1e9:.2f}B" if x * FX >= 1e9 else f"KRW {x*FX/1e6:,.3f}M"

def screen(A=200000, bp=5, p=4, t=0.05, x=0.0005, y=0.0015):
    """investment, trading cost bp, times a year, share changed each time, transaction tax, rural development tax"""
    yc = A * bp / 1e4 * 2 * t * p  # assets/kr_screens.js:106
    sell = A * t * p; tax = sell * (x + y)  # assets/kr_panels.js:36
    return yc, sell, tax, tax + yc

yc, sell, tax, tot = screen()
print("first state (KRW 270M, 5bp, quarterly, 5%)")
print(f"  trading cost {won(yc)}({yc/200000*100:.2f}%), yearly sales {won(sell)}")
print(f"  taxes {won(tax)}, total {won(tot)}({tot/200000*100:.2f}%)")
print("\nyearly burden (% of investment, cost+taxes)")
print(f"{'share':<9}{'yearly':>13}{'quarterly':>13}{'monthly':>13}")
for t in (0.01, 0.05, 0.10, 0.20):
    cells = [screen(p=p, t=t) for p in (1, 4, 12)]
    print(f"{t*100:>5.0f}%   " + "".join(f"{r[0]/2000:.3f}+{r[2]/2000:.3f}".rjust(13) for r in cells))
print("\nchanging the cost bp leaves the tax as is (quarterly, 5%)")
for bp in (0, 5, 15, 30):
    r = screen(bp=bp); print(f"  {bp:>2}bp: cost {r[0]/2000:.3f}% + tax {r[2]/2000:.3f}% = {r[3]/2000:.3f}%")

print("\nharvest backtest table: trade size (= cost x 10000 / 5)")
print("and the yearly cost + tax it creates")
for o in P["tlh"]:
    turn = o["cost"] * 1e4 / 5; yr = o["years"]
    sold = turn / 2  # sales and buybacks taken as about half each; 0.20% tax on the sell side only
    print(f"  N={o['N']}·{-o['thr']*100:>3.0f}%:{o['n_trades']:>4} trades, size {turn*100:>5.1f}%, yr {o['cost']/yr*100:.3f}% + {sold*0.002/yr*100:.3f}%")
bad = {bp: P["tlh"][0]["cost"] * bp / 5 * 1e4 / 5 for bp in (5, 10)}
print(f"\nif only the batch used 10bp, table trade size: {bad[5]*100:.1f}% → {bad[10]*100:.1f}% (wrong)")
print(f"batch value left in the data P.rates.cost_bp = {P['rates']['cost_bp']} (screen ignores it)")
