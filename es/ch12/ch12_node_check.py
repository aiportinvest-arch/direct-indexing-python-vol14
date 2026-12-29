# Capítulo 12: correr en node el init() y r5() originales de la pantalla y cotejar con el recálculo en Python.
# Sin navegador solo se imita $: las entradas son objetos vacíos con valor, las salidas objetos que reciben texto.
import os, sys, re, json, subprocess, shutil
from pathlib import Path
import contextlib, io
with contextlib.redirect_stdout(io.StringIO()):
    from ch12_three_screens import net, three, after_tax, won

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch12/out/."); sys.exit(2)
if not shutil.which("node"): print("Falta node. Lea los archivos de salida en ch12/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); kr = (ROOT / "assets" / "kr_screens.js").read_text(encoding="utf-8")
html = (ROOT / "src" / "index.html").read_text(encoding="utf-8")

def screen(i):  # un bloque def(i,{...})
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
    bad = max(abs(x - y) for x, y in zip(a, b)); print(f"{label}: diferencia máxima {bad:.0e} {'igual' if bad < 1e-6 else 'distinto'}")
    return bad < 1e-6

ok = show("la ventaja desaparece tras costos (neta)", [J["s22"][4]], [net(.4, -.5, .3, .05)[0]])
for t in ("0", "20", "22"): ok &= show(f"escenario después de impuestos (largo {t}%)", J["s24"][t], after_tax(int(t)))
ok &= show("tres enfoques (valores finales)", sorted(x[2] for x in J["r5"]), sorted(v for _, v in three().values()))
print("\nvalores de las funciones de pantalla:")
print("  barras de ventaja neta", [round(x, 2) for x in J["s22"]])
print("  después de imp. (22%)", ", ".join(won(x) for x in J["s24"]["22"]))
print("  tres enfoques", ", ".join(won(v) for _, _, v in J["r5"]))
sys.exit(0 if ok else 1)
