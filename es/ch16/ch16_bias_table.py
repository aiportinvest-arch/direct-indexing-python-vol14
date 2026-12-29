# Capítulo 16: leer y contar la lista de control (BI) y la tabla de estado de datos (D.data_status), y ver si sus números coinciden con los datos.
import os, sys, re, ast, json
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT no está definida. Sin el código del sitio, lea los archivos de salida en ch16/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update/pipeline_kr/cache_kr"
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
BI = ast.literal_eval(re.search(r"const BI=(\[\[.*?\]\]);", s).group(1))
D, P, Q, SEAL = load("src_kr/data.js", "D"), load("src_kr/data2.js", "P"), load("src_kr/data4.js", "Q"), load("src_kr/seal.js", "KR_SEAL")

cnt = lambda xs: " · ".join(f"{k} {v}" for k, v in Counter(xs).items())
CAT = json.loads(re.search(r"DI_CAT=(\{.*\});", (ROOT / "assets/i18n_es.js").read_text(encoding="utf-8")).group(1))
CAT["지수 구성 종목·비중(KOSPI 200)"] = "Componentes y pesos del índice (KOSPI 200)"
tr = lambda t: CAT.get(t, t)  # tabla de textos del sitio
print(f"lista de control {len(BI)} filas · grados de impacto:", cnt(tr(b[3]) for b in BI))
STOCK = ("종목 수", "제외", "절세", "개별 종목"); ETF = ("성과", "판정")  # agrupar por palabras del nombre de pantalla (datos en coreano)
def group(where):
    a, b = any(k in where for k in STOCK), any(k in where for k in ETF)
    return "둘 다" if where.startswith("모든") else "개별 종목 모의" if a else "ETF 성과·판정" if b else "사실·비용 화면"
for g in ("개별 종목 모의", "ETF 성과·판정", "둘 다", "사실·비용 화면"):
    rows = [b for b in BI if group(b[2]) == g]
    GR = {"개별 종목 모의": "simulaciones de acciones", "ETF 성과·판정": "desempeño y veredicto de ETF", "둘 다": "ambos", "사실·비용 화면": "pantallas de hechos y costos"}
    print(f"  [{GR[g]}] {len(rows)} filas\n   ", ", ".join(f"{tr(b[0])} ({tr(b[3])})" for b in rows))

print(f"\ntabla de estado de datos {len(D['data_status'])} filas:", cnt(tr(r[3]) for r in D["data_status"]))
cons = json.loads((C / "constituents.json").read_text(encoding="utf-8"))["cons"]; px = json.loads((C / "prices.json").read_text(encoding="utf-8"))["px"]
name = {c["code"]: c["name"] for c in cons}; two, five = {t["t"] for t in D["top"]}, set(Q["tick"])
print("filas cuyo resultado empieza con '200,':", [tr(r[0])[:28] for r in D["data_status"] if r[2].startswith("200, ")])
print(f"conteos reales: componentes {len(cons)} → con precios {sum(c in px for c in name)} → datos 2 años {D['n_received']} → los 5 años {Q['n']}")
start = {name[c]: min(px[c]) for c in name if c in px}
gone = sorted((start[n], n) for n in start if n not in five)
NM = {"달바글로벌": "Dalba Global", "LG씨엔에스": "LG CNS", "산일전기": "Sanil Electric", "HD현대마린솔루션": "HD Hyundai Marine Solution", "에이피알": "APR", "에코프로머티": "EcoPro Materials", "두산로보틱스": "Doosan Robotics", "이수스페셜티케미컬": "ISU Specialty Chemical", "OCI": "OCI", "LG에너지솔루션": "LG Energy Solution", "SK스퀘어": "SK Square"}
print(f"{len(gone)} acciones fuera del grupo de 5 años (inicio de precios más reciente primero):", ", ".join(f"{NM.get(n, n)}({d[:7]})" for d, n in reversed(gone)))
wt = {c["name"]: c["w"] for c in cons}
print(f"peso actual de las excluidas: {sum(wt[n] for _, n in gone) / sum(wt.values()):.1%}")

n_kr = len(SEAL["chosen"]); m = re.search(r"'(\d+)개 사전 고정", s).group(1)  # texto '17 fijados de antemano'
print(f"\ntexto de la fila de selección de ETF: {m} · lista sellada {n_kr} + 1 referencia = {n_kr + 1} · filas en la tabla de desempeño {len(P['etf5y'])}")
