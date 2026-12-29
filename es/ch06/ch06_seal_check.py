# Capítulo 6: rehacer el hash del sello con la misma regla de orden y ver qué está dentro del hash y qué fuera.
import os, sys, ast, json, copy, hashlib
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch06/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); K = ROOT / "update" / "pipeline_kr"
SEL = json.load(open(K / "cache_kr" / "etf_selection.json", encoding="utf-8"))
F = ("base", "rule", "min_cap_eok", "latest_start", "criteria", "chosen")

def seal(o):
    body = json.dumps({k: o[k] for k in F}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()
def changed(edit):
    o = copy.deepcopy(SEL); edit(o); return seal(o)

print("hash anotado ", SEL["sha256"][:32], "…")
print("valor rehecho", seal(SEL)[:32], "…", "coincide" if seal(SEL) == SEL["sha256"] else "NO coincide")

print("\n[Cambiando una sola cosa]")
def cap(o): o["chosen"][0]["cap"] += 1
def dot(o): o["rule"] += "."
print("  piso de patrimonio 100 → 500        ", changed(lambda o: o.update(min_cap_eok=500))[:16])
print("  un punto al final de la regla       ", changed(dot)[:16])
print("  valor del primer ETF +100 M wones   ", changed(cap)[:16])
print("  hora del sello a otro día           ", changed(lambda o: o.update(sealed_at="2030-01-01"))[:16], "(igual)")
print("  lista de candidatos vaciada         ", changed(lambda o: o.update(considered=[]))[:16], "(igual)")

# la frase de la regla es el texto de cabecera del código fuente y coincide con el resultado
src = (K / "select_etfs_kr.py").read_text(encoding="utf-8"); tree = ast.parse(src)
print("\n[Frase de la regla] igual al texto de cabecera:", ast.get_docstring(tree, clean=False).strip() == SEL["rule"])
print("  frase:", SEL["rule"].split("\n")[2].split(", 유형은")[0])
TYPES = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "TYPES")
got = Counter(x["type"] for x in SEL["chosen"])
print(f"  tabla de tipos del código: {len(TYPES)} tipos; tipos con máximo 2:", ", ".join(x[0] for x in TYPES if x[3] == 2))
print("  tipos que recibieron 2:", ", ".join(k for k, v in got.items() if v == 2))
print("  tipos sin ninguno:", ", ".join(x[0] for x in TYPES if x[0] not in got))
bad = [x for x in SEL["considered"] if not x["ok"]]
print(f"  de {len(SEL['considered'])} candidatos vistos, {len(bad)} sin historia suficiente; {len(SEL['chosen'])} elegidos")

# se puede rehacer el hash solo con la copia del sello que pasó a la pantalla
t = (ROOT / "src_kr" / "seal.js").read_text(encoding="utf-8")
web = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
print("\n[Copia de pantalla] ingredientes del hash que faltan:", [k for k in F if k not in web] or "ninguno")
print("  hora del sello:", web["sealed_at"], " criterios:", web["criteria"])
b = (K / "build_data_kr.py").read_text(encoding="utf-8").splitlines()[76]
print("  la línea del veredicto lee los criteria del sello:", "criteria" in b, "(0.10, 0.60 y 0.40 están escritos)")
