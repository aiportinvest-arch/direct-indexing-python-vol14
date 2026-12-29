# Chapter 9: run the screen's sim() directly in node and compare it with the Python port.
# rng and gauss come from index.html; the sim actually in use is
# only read from kr_screens4.js.
import json, os, random, shutil, subprocess, sys
from pathlib import Path
from ch09_sim_port import sim

node = shutil.which("node")
if "AIPORT_ROOT" not in os.environ or not node:
    print("AIPORT_ROOT or node is missing. Read the output files in ch09/out/.")
    sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
read = lambda p: (ROOT / p).read_text(encoding="utf8")
page = read("src/index.html").splitlines()
extra = read("assets/kr_screens4.js")
pick = lambda head: next(l for l in page if l.startswith(head))
head = pick("let seed=7;const rng") + "\n" + pick("function gauss(")
old = "\n".join(page[page.index(pick("function sim(")):])
old = old.split("\nfunction r3(")[0]
new = "let " + extra[extra.index("sim=function(){"):]
new = new.split("\n['tVm'")[0]

# inputs: (screen field, start value, min, max). Same ranges as the sliders
IN = dict(A=("tA", 200000, 20000, 1000000), Y=("tY", 8, 1, 15),
          thr=("tT", 5, 2, 20), rl=("tR", 22, 0, 50),
          rc=("tL", 22, 0, 40), bp=("tC", 5, 0, 30),
          mv=("tVm", 16, 5, 40), iv=("tVi", 25, 5, 60),
          mu=("tMu", 7, -5, 15))
R = random.Random(9)
cases = [{k: v[1] for k, v in IN.items()} | dict(seed=7, wash=True)]
for _ in range(60):
    c = {k: R.randint(v[2], v[3]) for k, v in IN.items()}
    cases.append(c | dict(seed=R.randint(1, 99),
                          wash=R.random() < 0.8))

TAIL = """
console.log(JSON.stringify(C.map(c=>{
 for(const k in I)$('#'+I[k][0]).value=c[k];
 seed=c.seed;wash=c.wash;const o=sim();
 return [o.cumL,o.cumT,o.deferCost,o.cost,o.net]})))"""

def run(body, cs):        # call the screen function with a fake $ that mimics the inputs
    prog = "\n".join((
        head, "let wash=true,V={};const $=s=>V[s]||(V[s]={});",
        body, f"const C={json.dumps(cs)},I={json.dumps(IN)};", TAIL))
    p = subprocess.run([node, "-"], input=prog, check=True,
                       capture_output=True, encoding="utf8")
    return json.loads(p.stdout)

out = run(new, cases); gap = 0
for c, js in zip(cases, out):
    o = sim(**c)
    py = [o[k] for k in ("loss", "tax", "later", "cost", "net")]
    gap = max([gap] + [abs(a - b) / max(1, abs(b))
                       for a, b in zip(py, js)])
off = sum(not c["wash"] for c in cases)
print(f"{len(cases)} input sets ({off} of them ignore the rule)")
print(f"largest relative difference, Python vs screen function: {gap:.0e}")
print("screen result at the start values (dollars)")
for k, x in zip(("realized loss", "tax saved", "tax later", "trading cost",
                 "net effect"), out[0]): print(f"  {k} {x:,.2f}")
base = [dict(c, mv=16, iv=25, mu=7) for c in cases]
same = max(abs(a - b) for x, y in
           zip(run(old, base), run(new, base)) for a, b in zip(x, y))
print(f"largest difference, old sim vs overlaid sim: {same:.0e} dollars")
