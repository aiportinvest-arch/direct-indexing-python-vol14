# 9장: 화면의 sim() 을 node 로 직접 돌려 파이썬 이식본과 견준다.
# rng·gauss 는 index.html, 실제로 쓰이는 sim 은
# kr_screens4.js 에서 읽기만 한다.
import json, os, random, shutil, subprocess, sys
from pathlib import Path
from ch09_sim_port import sim

node = shutil.which("node")
if "AIPORT_ROOT" not in os.environ or not node:
    print("AIPORT_ROOT 또는 node 가 없다. ch09/out/ 의 출력 파일을 읽으면 된다.")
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

# 입력: (화면 칸, 처음 값, 최소, 최대). 슬라이더 범위 그대로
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

def run(body, cs):        # 입력 칸을 흉내 낸 $ 로 화면 함수를 부른다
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
print(f"입력 {len(cases)}벌 (그중 규칙 무시 {off}벌)")
print(f"파이썬과 화면 함수의 최대 상대 차이 {gap:.0e}")
print("처음 값의 화면 결과(달러)")
for k, x in zip(("확정 손실", "줄인 세금", "늘 세금", "매매비용",
                 "순효과"), out[0]): print(f"  {k} {x:,.2f}")
base = [dict(c, mv=16, iv=25, mu=7) for c in cases]
same = max(abs(a - b) for x, y in
           zip(run(old, base), run(new, base)) for a, b in zip(x, y))
print(f"옛 sim 과 덧씌운 sim 의 최대 차이 {same:.0e}달러")
