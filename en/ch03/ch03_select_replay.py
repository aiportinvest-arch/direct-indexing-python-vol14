# Chapter 3: did the 16 comparison ETFs really come from 'rules'? Pick again from the saved candidate log (etf_selection.json).
# The rule table TYPES is taken from select_etfs_kr.py with ast (no collection is run). The seal hash is recomputed too.
import os, sys, ast, re, json, hashlib
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch03/out/."); sys.exit(2)
P = Path(os.environ["AIPORT_ROOT"]) / "update" / "pipeline_kr"
tree = ast.parse((P / "select_etfs_kr.py").read_text(encoding="utf-8"))
want = {"MINCAP", "LATEST_START", "TYPES"}
cfg = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in want}
S = json.loads((P / "cache_kr" / "etf_selection.json").read_text(encoding="utf-8"))

def pick(rows, mincap):  # walk in order of net assets and keep at most k with enough history
    chosen = []
    for name, inc, exc, k, _ in cfg["TYPES"]:
        c = [x for x in rows if x["type"] == name and x["cap"] >= mincap]
        assert all(re.search(inc, x["name"]) and not (exc and re.search(exc, x["name"])) for x in c), name
        ok = [x for x in sorted(c, key=lambda x: -x["cap"]) if x["start"] <= cfg["LATEST_START"]]
        chosen += [(name, x["name"]) for x in ok[:k]]
    return chosen

log = S["considered"]; got = pick(log, cfg["MINCAP"]); saved = [(x["type"], x["name"]) for x in S["chosen"]]
print(f"candidate log {len(log)} rows → {len(got)} ETFs re-picked by the rules, {'same' if got == saved else 'differs'} as the saved list")
print(f"\n{'type':<16}{'max':>3}{'scanned':>8}{'short hist.':>12}{'picked':>7}")
for name, _, _, k, _ in cfg["TYPES"]:
    c = [x for x in log if x["type"] == name]
    print(f"{name:<16}{k:>4}{len(c):>5}{sum(not x['ok'] for x in c):>7}{sum(t == name for t, _ in got):>6}")

for cap in (100, 200, 500):
    g = pick(log, cap); print(f"net asset floor {cap} (100M won): {len(g)} ETFs, empty types {len(cfg['TYPES']) - len({t for t, _ in g})}")
print("  (dropped when the floor is raised to 500:", ", ".join(n for t, n in got if (t, n) not in pick(log, 500)) + ")")

body = json.dumps({k: S[k] for k in ("base", "rule", "min_cap_eok", "latest_start", "criteria", "chosen")}, ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(body.encode("utf-8")).hexdigest()
print(f"\nseal hash recomputed {h[:16]}…  stored {S['sha256'][:16]}…  {'same' if h == S['sha256'] else 'differs'}")
print("rule sentence inside the hash:", re.search(r"유형별[^,]*", S["rule"]).group(0))
print("is the keyword rule table inside the hash:", "저변동|로우볼" in body)
print("types with a maximum of 2:", ", ".join(t[0] for t in cfg["TYPES"] if t[3] == 2))
print("seal time written in the file:", S["sealed_at"])
