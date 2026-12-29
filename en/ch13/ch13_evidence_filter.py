# Chapter 13: the direction chips of the public research table filter by prefix. Count which rows each chip keeps, and whether the source line matches the table.
import os, sys, re, ast
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch13/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
EV = ast.literal_eval(re.search(r"const EV=(\[\[.*?\]\]);", s).group(1))
short = lambda t: re.split(r"[(·“ ]", t)[0]

CAT = __import__("json").loads(re.search(r"DI_CAT=(\{.*\});", (ROOT / "assets/i18n_en.js").read_text(encoding="utf-8")).group(1))
en = lambda t: CAT.get(t, CAT.get(t.strip(), t))  # the site's English string table
CHIPS = {"": "All", "우위": "Outperf.", "조건부": "Conditional", "열위": "Underperf."}  # chip values are Korean data

def screen(f):  # the filter at kr_screens.js:111
    return [e for e in EV if not f or e[2].startswith(f)]
def exact(f):  # only when the word before the parenthesis equals the chip
    return [e for e in EV if not f or e[2].split("(")[0].strip() == f]

print(f"research table: {len(EV)} rows")
for chip in ("", "우위", "조건부", "열위"):  # outperformance, conditional, underperformance
    a, b = screen(chip), exact(chip)
    print(f"  chip {CHIPS[chip]:11} screen {len(a)} rows  exact match {len(b)} rows")
    if chip and len(a) != len(b):
        print("     wrongly kept:", [(en(e[0]), en(e[2])) for e in a if e not in b])

blk = s[s.index("def(21,"):s.index("/* ---- 22 ")]
names = re.search(r"\$\{src\('([^']*?) 공개 자료", blk).group(1).split("·")  # text before 'public materials'
table = [short(e[0]) for e in EV]
print("\nnames in the source line:", names)
print("first words in table    :", [short(en(e[0])) for e in EV])
print("only in the source line :", [n for n in names if not any(n in e[0] for e in EV)])
print("only in the table       :", [short(en(e[0])) for e in EV if not any(n in e[0] for n in names)])

kinds = {}
for e in EV:
    k = "provider" if "사업자" in e[3] else "university center" if "대학" in e[3] else "educational material" if "교육" in e[3] else "this site" if "우리" in e[0] else "nature not stated in notes"
    kinds.setdefault(k, []).append(short(en(e[0])))
print("\nnature of the sources, judged from the notes column")
for k, v in kinds.items(): print(f"  {k}: {len(v)} rows {v}")
