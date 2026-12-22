# 12장: 화면 원본의 init() 과 r5() 를 node 에서 그대로 실행해 파이썬 재계산과 맞춘다.
# 브라우저가 없으므로 $ 만 흉내 낸다: 입력 칸은 값을 들고 있는 빈 객체, 출력 칸은 글자를 받는 객체.
import os, sys, re, json, subprocess, shutil
from pathlib import Path
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from ch12_three_screens import net, three, after_tax, won

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
if not shutil.which("node"): print("node 가 없다. ch12/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); kr = (ROOT / "assets" / "kr_screens.js").read_text(encoding="utf-8")
html = (ROOT / "src" / "index.html").read_text(encoding="utf-8")

def screen(i):  # def(i,{...}) 한 덩어리
    a = kr.index(f"\ndef({i},"); return kr[a:kr.index("\n/* ----", a)]

usd = re.search(r"krwFmt=.*?;", (ROOT / "build_site.py").read_text(encoding="utf-8")).group(0)
r5 = html[html.index("function r5(){"):html.index("let cmpKey=")]
r5 = r5.replace("rows.forEach(r=>r.diff=r.end-base);", "rows.forEach(r=>r.diff=r.end-base);OUT.r5=rows.map(r=>[r.name,r.cost,r.end]);", 1)
JS = """
const E={},OUT={};const $=s=>E[s]??={value:0,textContent:'',innerHTML:''};const $$=()=>[];
const f1=x=>x.toFixed(1),f2=x=>x.toFixed(2),pc=x=>x,tE=()=>'',tM=()=>'',tU=()=>'',four=()=>'',src=()=>'';
const usd=x=>x;let last;const bars=(s,l,v)=>{last=v},tbl=()=>'',P={tlh:[]};const DEF={};const def=(i,o)=>DEF[i]=o;const CMP=[];
let cmpKey='name',cmpDir=1;
const setAll=(h)=>{for(const m of h.matchAll(/id="(\\w+)"[^>]*? value="([^"]*)"/g))$('#'+m[1]).value=m[2]};
""" + screen(22) + "\n" + screen(24) + "\n" + r5 + """
setAll(DEF[22].html());DEF[22].init();OUT.s22=last;
setAll(DEF[24].html());OUT.s24={};for(const t of [0,20,22]){$('#xTl').value=t;DEF[24].init();OUT.s24[t]=last}
setAll(HTML5);r5();console.log(JSON.stringify(OUT));
"""
p5 = html[html.index('<section class="panel" id="p-5">'):]; p5 = p5[:p5.index("</section>")]
p = subprocess.run(["node", "-"], input="const HTML5=" + json.dumps(p5) + ";" + JS, capture_output=True, text=True, encoding="utf-8")
if p.returncode: print(p.stderr[:800]); sys.exit(1)
J = json.loads(p.stdout)

def show(label, a, b):
    bad = max(abs(x - y) for x, y in zip(a, b)); print(f"{label}: 최대 차이 {bad:.0e} {'같음' if bad < 1e-6 else '다름'}")
    return bad < 1e-6

ok = show("비용 후 우위 소멸(순이점)", [J["s22"][4]], [net(.4, -.5, .3, .05)[0]])
for t in ("0", "20", "22"): ok &= show(f"세후 시나리오(장기 {t}%)", J["s24"][t], after_tax(int(t)))
ok &= show("세 방식 비교(끝 값)", sorted(x[2] for x in J["r5"]), sorted(v for _, v in three().values()))
print("\n화면 함수가 낸 값:")
print("  순이점 막대", [round(x, 2) for x in J["s22"]])
print("  세후(22%)", ", ".join(won(x) for x in J["s24"]["22"]))
print("  세 방식 비교", ", ".join(won(v) for _, _, v in J["r5"]))
sys.exit(0 if ok else 1)
