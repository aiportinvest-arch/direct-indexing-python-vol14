# Chapter 6: rebuild the seal hash with the same ordering rule and check what is inside the hash and what is outside.
import os, sys, ast, json, copy, hashlib
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch06/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); K = ROOT / "update" / "pipeline_kr"
SEL = json.load(open(K / "cache_kr" / "etf_selection.json", encoding="utf-8"))
F = ("base", "rule", "min_cap_eok", "latest_start", "criteria", "chosen")

def seal(o):
    body = json.dumps({k: o[k] for k in F}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()
def changed(edit):
    o = copy.deepcopy(SEL); edit(o); return seal(o)

print("recorded hash", SEL["sha256"][:32], "…")
print("rebuilt value", seal(SEL)[:32], "…", "match" if seal(SEL) == SEL["sha256"] else "MISMATCH")

print("\n[Change just one thing]")
def cap(o): o["chosen"][0]["cap"] += 1
def dot(o): o["rule"] += "."
print("  net asset floor 100 → 500           ", changed(lambda o: o.update(min_cap_eok=500))[:16])
print("  one period added to the rule text   ", changed(dot)[:16])
print("  first ETF market value +100M won    ", changed(cap)[:16])
print("  seal time set to another day        ", changed(lambda o: o.update(sealed_at="2030-01-01"))[:16], "(same)")
print("  candidate list emptied              ", changed(lambda o: o.update(considered=[]))[:16], "(same)")

# is the rule sentence the header text of the source file, and do sentence and result agree
src = (K / "select_etfs_kr.py").read_text(encoding="utf-8"); tree = ast.parse(src)
print("\n[Rule sentence] same as the source header text:", ast.get_docstring(tree, clean=False).strip() == SEL["rule"])
print("  sentence:", SEL["rule"].split("\n")[2].split(", 유형은")[0])
TYPES = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "TYPES")
got = Counter(x["type"] for x in SEL["chosen"])
print(f"  type table in code: {len(TYPES)} types; types whose maximum is 2:", ", ".join(x[0] for x in TYPES if x[3] == 2))
print("  types that actually got 2:", ", ".join(k for k, v in got.items() if v == 2))
print("  types that got none:", ", ".join(x[0] for x in TYPES if x[0] not in got))
bad = [x for x in SEL["considered"] if not x["ok"]]
print(f"  of {len(SEL['considered'])} candidates examined, {len(bad)} lacked history; {len(SEL['chosen'])} picked")

# can the hash be rebuilt from the seal copy sent to the screen alone
t = (ROOT / "src_kr" / "seal.js").read_text(encoding="utf-8")
web = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
print("\n[Screen copy] hash ingredients missing:", [k for k in F if k not in web] or "none")
print("  seal time:", web["sealed_at"], " verdict criteria:", web["criteria"])
b = (K / "build_data_kr.py").read_text(encoding="utf-8").splitlines()[76]
print("  does the verdict line read the criteria of the seal file:", "criteria" in b, "(0.10, 0.60, 0.40 are typed in)")
