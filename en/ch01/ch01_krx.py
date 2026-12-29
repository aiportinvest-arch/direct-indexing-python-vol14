# Chapter 1: pull krx(), which turns the US screen code into the Korea version, out of build_site.py and run it.
# (1) How many symbols SYMMAP turns into how many, (2) whether applying krx to src/screens*.js gives
# assets/kr_screens*.js character for character, (3) how the money display function changes.
import os, sys, ast, re, warnings
from pathlib import Path
warnings.filterwarnings("ignore", category=SyntaxWarning)   # the '\d' warning at build_site.py line 33 does not affect results
from collections import defaultdict

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch01/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

# 1) Take only SYMMAP and krx from build_site.py (the full build is not run: it deletes and rewrites site/ and dist/)
src = (ROOT / "build_site.py").read_text(encoding="utf-8")
body = []
for node in ast.parse(src).body:
    names = {t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)}
    if isinstance(node, ast.FunctionDef): names.add(node.name)
    if names & {"SYMMAP", "krx"}: body.append(node)
ns = {"re": re}
exec(compile(ast.Module(body=body, type_ignores=[]), "build_site.py", "exec"), ns)
SYMMAP, krx = ns["SYMMAP"], ns["krx"]

# 2) Symbol table: 17 US symbols → how many Korean ETF names?
inv = defaultdict(list)
for k, v in SYMMAP.items(): inv[v].append(k)
print(f"SYMMAP: {len(SYMMAP)} US symbols → {len(inv)} Korean names")
for v, ks in inv.items():
    if len(ks) > 1: print(f"  two into one: {' + '.join(ks)} → {v}")

# 3) The five screen code files: krx(src) == assets/kr_* ?
for i in ["", "2", "3", "4", "5"]:
    a = (ROOT / "src" / f"screens{i}.js").read_text(encoding="utf-8")
    b = (ROOT / "assets" / f"kr_screens{i}.js").read_text(encoding="utf-8")
    k = krx(a)
    nd = sum(1 for x, y in zip(a.splitlines(), b.splitlines()) if x != y)
    print(f"screens{i}.js  original {len(a):>6} chars → converted {len(k):>6} chars  same as kr_screens{i}.js={k == b}  lines changed {nd}")
    for n, (x, y) in enumerate(zip(k.splitlines(), b.splitlines()), 1):
        if x != y:
            j = next((j for j, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
            print(f"    only line {n} differs: converted …{x[j - 12:j + 10]}…  copy …{y[j - 12:j + 11]}…")

# 4) Money display function: feed the usd of index.html line 132 to krx
line = (ROOT / "src" / "index.html").read_text(encoding="utf-8").splitlines()[131]
usd_us = re.search(r"usd=x=>.*?;", line).group(0)
usd_kr = krx(usd_us)
print("original:", usd_us)
print("converted:", usd_kr)

# 5) Field label 'account size ($)': kr_screens5.js keeps ($); a rule in i18n_kr.js turns it into won on screen
s5 = (ROOT / "assets" / "kr_screens5.js").read_text(encoding="utf-8")
print("field label in kr_screens5.js:", re.search(r"<label>(계좌 크기\(\$\))</label>", s5).group(1))
rule = (ROOT / "assets" / "i18n_kr.js").read_text(encoding="utf-8")
print("rule present in i18n_kr.js:", r"[/\(\$\)/g, '(원)']" in rule, "→ on screen:", re.sub(r"\(\$\)", "(원)", "계좌 크기($)"))
