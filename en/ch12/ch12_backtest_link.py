# Chapter 12: put the Chapter 10 backtest values the screen does not pull in into the 'edge vanishes after costs' formula, and check the rate label in its footnote.
import os, sys, json, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch12/out/."); sys.exit(2)
A = Path(os.environ["AIPORT_ROOT"]) / "assets"
read = lambda n: json.loads(re.search(r"const P=(\{.*\});", (A / n).read_text(encoding="utf-8"), re.S).group(1))
KR, US = read("kr_data2.js"), read("data2.js")
nm = lambda o: f"N={o['N']}·-{o['thr']*100:.0f}%"

print("1) which rates produced the footnote's 'after tax x%' (net_ann_pct)?")
print(f"  {'':<14}{'stored':>7}{'22/22':>8}{'32/20':>8}")
for tag, P in (('Korea', KR), ('US', US)):
    for o in P["tlh"]:
        f = lambda rl, rc: (o["loss_pct_init"] * (rl - rc) - o["cost"]) / o["years"] * 100
        print(f"  {tag} {nm(o):<10}{o['net_ann_pct']*100:>7.2f}%{f(.22, .22):>7.2f}%{f(.32, .20):>7.2f}%")
print(f"  rates in the data: Korea {KR['rates']['r_loss']}/{KR['rates']['r_liq']}, US {US['rates']['r_loss']}/{US['rates']['r_liq']}")
print("  rates in the screen text:", re.search(r"\(\uc138\uc728 ([^,]+),", (A / "kr_screens.js").read_text(encoding="utf-8")).group(1))

print("\n2) backtest values in the net-edge formula (fee 0.30%, ETF 0.05%)")
print(f"  {'':<14}{'edge':>6}{'pretax':>8}{'net':>7}{'breakev.':>10}")
for tag, P, rl, rc in (('Korea', KR, .22, .22), ('Korea*', KR, .32, .20), ('US', US, .32, .20)):
    for o in P["tlh"]:
        y = o["years"]; a = o["loss_pct_init"] * (rl - rc) / y * 100
        p = ((1 + o["pretax_ret_tlh"]) ** (1 / y) - (1 + o["pretax_ret_hold"]) ** (1 / y)) * 100 - o["cost"] / y * 100
        print(f"  {tag:<5} {nm(o):<10}{a:>6.2f}%{p:>8.2f}%{a+p-.3+.05:>7.2f}%{a+p+.05:>8.2f}%")
print("  * Korea-version backtest with rates 32/20 applied")
print("  pretax = difference in compound annual return - trading cost")
