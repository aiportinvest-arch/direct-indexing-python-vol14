# Chapter 13: why the Korea-language bar screen prints a broken account label. Port the dollar-to-won substitution rules to Python and reproduce it.
import os, sys, re, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch13/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def js_round(x): return int(x + 0.5)  # JS Math.round (positive numbers)
def fmt(v):  # i18n_kr.js:9
    return re.sub(r"\.?0+$", "", f"{v / 1e8:.2f}") + "억 원" if v >= 1e8 else f"{js_round(v / 1e4):,}만 원"  # 100M won / 10K won
num = lambda s: float(s.replace(",", ""))
RULES = [  # dollar rules of i18n_kr.js:11-14, in order
    (r"\(\$\)", lambda m: "(원)"),  # (won)
    (r"\$(\d+)\.(\d\d)(?!\d)", lambda m: f"{js_round(float(m[1] + '.' + m[2]) * 1000):,}원"),  # won
    (r"\$(\d[\d,]*)k(?![A-Za-z])", lambda m: fmt(num(m[1]) * 1000 * 1350)),
    (r"\$(\d[\d,]*)(?![\d,])", lambda m: fmt(num(m[1]) * 1350)),
]
def tr(s, rules=RULES):
    for rx, f in rules: s = re.sub(rx, f, s)
    return s
cat = json.loads(re.search(r"DI_CAT=(\{.*\});", (ROOT / "assets/i18n_ko.js").read_text(encoding="utf-8")).group(1))
src = (ROOT / "assets/i18n_kr.js").read_text(encoding="utf-8")
print("Korean string table:", len(cat), "lines; minimum-amount labels containing K:", sum(bool(re.search(r"\$\d+K", k)) for k in cat))
print("lowercase-k rule in the source:", "k(?![A-Za-z])/g" in src, "| uppercase-K rule:", "K(?![A-Za-z])/g" in src)

# labels the bar chart builds: ticks '$'+v.toFixed(0)+'K', line label 'My account $'+a.toFixed(1)+'K'
print("\noriginal text → after substitution (Korea-language screen now)")
for s, usd in [("$0K", 0), ("$250K", 250e3), ("My account $5.0K", 5e3), ("My account $20.0K", 20e3), ("My account $100.0K", 100e3), ("$1,000", 1e3), ("$100,000", 1e5)]:
    print(f"{s} → {tr(s)}  (meant: {fmt(usd * 1350)})")

# fixed rule: accept decimals and both k and K, and try it before the two-decimal (growth multiple) rule
FIX = [RULES[0], (r"\$(\d[\d,]*(?:\.\d+)?)[kK](?![A-Za-z])", lambda m: fmt(num(m[1]) * 1000 * 1350))] + RULES[1:2] + RULES[3:]
print("\nwith the fixed rule")
for s in ("$0K", "$250K", "My account $5.0K", "My account $20.0K", "$1.85", "$1,000"):
    print(f"{s} → {tr(s, FIX)}")
