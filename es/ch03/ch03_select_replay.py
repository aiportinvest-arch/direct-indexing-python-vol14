# Capítulo 3: ¿salieron de verdad de 'reglas' los 16 ETF comparados? Se eligen otra vez desde el registro de candidatos (etf_selection.json).
# La tabla de reglas TYPES se toma de select_etfs_kr.py con ast (no se recolectan datos). Se recalcula también el hash del sello.
import os, sys, ast, re, json, hashlib
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch03/out/."); sys.exit(2)
P = Path(os.environ["AIPORT_ROOT"]) / "update" / "pipeline_kr"
tree = ast.parse((P / "select_etfs_kr.py").read_text(encoding="utf-8"))
want = {"MINCAP", "LATEST_START", "TYPES"}
cfg = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in want}
S = json.loads((P / "cache_kr" / "etf_selection.json").read_text(encoding="utf-8"))

def pick(rows, mincap):  # recorre por patrimonio y conserva como máximo k con historia suficiente
    chosen = []
    for name, inc, exc, k, _ in cfg["TYPES"]:
        c = [x for x in rows if x["type"] == name and x["cap"] >= mincap]
        assert all(re.search(inc, x["name"]) and not (exc and re.search(exc, x["name"])) for x in c), name
        ok = [x for x in sorted(c, key=lambda x: -x["cap"]) if x["start"] <= cfg["LATEST_START"]]
        chosen += [(name, x["name"]) for x in ok[:k]]
    return chosen

log = S["considered"]; got = pick(log, cfg["MINCAP"]); saved = [(x["type"], x["name"]) for x in S["chosen"]]
print(f"registro de candidatos {len(log)} filas → {len(got)} ETF elegidos otra vez por las reglas, {'igual' if got == saved else 'distinto'} a la lista guardada")
print(f"\n{'tipo':<16}{'máx':>3}{'vistos':>7}{'poca hist.':>11}{'elegidos':>9}")
for name, _, _, k, _ in cfg["TYPES"]:
    c = [x for x in log if x["type"] == name]
    print(f"{name:<16}{k:>4}{len(c):>5}{sum(not x['ok'] for x in c):>7}{sum(t == name for t, _ in got):>6}")

for cap in (100, 200, 500):
    g = pick(log, cap); print(f"piso de patrimonio {cap} (100 M wones): {len(g)} ETF, tipos vacíos {len(cfg['TYPES']) - len({t for t, _ in g})}")
print("  (lo que sale al subir el piso a 500:", ", ".join(n for t, n in got if (t, n) not in pick(log, 500)) + ")")

body = json.dumps({k: S[k] for k in ("base", "rule", "min_cap_eok", "latest_start", "criteria", "chosen")}, ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(body.encode("utf-8")).hexdigest()
print(f"\nhash del sello recalculado {h[:16]}…  guardado {S['sha256'][:16]}…  {'igual' if h == S['sha256'] else 'distinto'}")
print("frase de la regla dentro del hash:", re.search(r"유형별[^,]*", S["rule"]).group(0))
print("¿está la tabla de palabras clave dentro del hash?:", "저변동|로우볼" in body)
print("tipos con máximo 2:", ", ".join(t[0] for t in cfg["TYPES"] if t[3] == 2))
print("hora del sello escrita en el archivo:", S["sealed_at"])
