# Chapter 13: the same minimum amounts are written separately in four places of the screen code. Read the four copies and compare them.
import os, sys, re, ast
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch13/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
html = (ROOT / "src/index.html").read_text(encoding="utf-8")
s1 = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
s4 = (ROOT / "assets/kr_screens4.js").read_text(encoding="utf-8")
FX = 1350  # exchange-rate constant in build_data_kr.py:40 and build_site.py:39

def won(v):  # same rounding as krwFmt on screen
    return "KRW " + (f"{v / 1e6:,.0f}" if v >= 1e8 else f"{v / 1e6:,.2f}") + "M"
def dollars(text):  # every $number in a string
    return [int(x.replace(",", "")) for x in re.findall(r"\$(\d[\d,]*)", text)]

# the JS arrays hold only quoted strings and numbers, so Python can read them as literals
PROV = ast.literal_eval(re.search(r"const PROV=(\[\[.*?\]\]);", html).group(1))
BARS = ast.literal_eval(re.search(r"EXTRA\[7\]=function\(\)\{const M=(\[\[.*?\]\]);", s4).group(1))
MINS = dict(re.findall(r"'([^']+)':(\d+)", re.search(r"const mins=\{(.*?)\};", s1).group(1)))
SIZE = ast.literal_eval(re.search(r"'공개 최소 금액\(2차\)'\],(\[\[.*?\]\])\)", s1).group(1))  # header: published minimum (secondary)

STATUS = {"2차": "Secondary", "미확인": "Unverified"}
print(f"A fact table PROV    {len(PROV)} rows  status:", {STATUS[k]: sum(r[4] == k for r in PROV) for k in sorted({r[4] for r in PROV})})
print(f"B bar array M        {len(BARS)} items (thousands of dollars)")
print(f"C filter dict mins   {len(MINS)} items (dollars)")
print(f"D account-size table {len(SIZE)} rows  (last row is an index ETF)")

KEY = ["Fidelity", "Public", "Frec", "Schwab", "Vanguard", "Wealthfront", "KB증권", "NH투자증권"]
LABEL = {"KB증권": "KB Sec.", "NH투자증권": "NH Inv."}
print("\nminimum by provider (thousands of dollars). - = no row in that copy")
print("                 A       B       C       D")
for k in KEY:
    a = sorted({d for r in PROV if r[0].startswith(k) for d in dollars(r[1])})
    b = sorted(int(m[1] * 1000) for m in BARS if m[0].startswith(k))
    c = sorted(int(v) for n, v in MINS.items() if n.startswith(k))
    d = sorted({x for r in SIZE if r[0].startswith(k) for x in dollars(r[1])})
    raw = [r[1] for r in PROV if r[0].startswith(k)][0]
    cell = lambda v, own: "/".join(f"{x // 1000}" for x in v) if v else ("KRW" if own else "-")  # KRW: published in won only
    row = [cell(a, "만 원" in raw), cell(b, 0), cell(c, 0), cell(d, any(r[0].startswith(k) for r in SIZE))]  # "man won"
    print(f"{LABEL.get(k, k):11}" + "".join(f"{x:>8}" for x in row))

lo, hi = min(m[1] for m in BARS) * 1000 * FX, max(m[1] for m in BARS) * 1000 * FX
print(f"\nrange of the bar array: ${lo / FX:,.0f} to ${hi / FX:,.0f} = {won(lo)} to {won(hi)}")
print("filter by account size (copy C)")
for acct in (5000, 20000, 100000, 250000, 300000):
    ok = [n for n, v in MINS.items() if int(v) <= acct]
    print(f"  ${acct:>7,}: {len(ok)} cases", "- Vanguard is not in the dict, so it is left out" if acct >= 250000 else "")
n_fx = {f: (ROOT / f).read_text(encoding="utf-8").replace("1,350", "1350").count("1350")
        for f in ("build_site.py", "update/pipeline_kr/build_data_kr.py", "assets/kr_panels.js", "assets/i18n_kr.js", "assets/kr_screens.js", "src/index.html")}
print("places where the exchange-rate constant 1350 is written:")
for f, n in n_fx.items():
    if n: print(f"  {f}: {n}")
