# Chapter 16: read and count the checklist (BI) and the data status table (D.data_status), and see whether the numbers in the tables match the data.
import os, sys, re, ast, json
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch16/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update/pipeline_kr/cache_kr"
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
BI = ast.literal_eval(re.search(r"const BI=(\[\[.*?\]\]);", s).group(1))
D, P, Q, SEAL = load("src_kr/data.js", "D"), load("src_kr/data2.js", "P"), load("src_kr/data4.js", "Q"), load("src_kr/seal.js", "KR_SEAL")

cnt = lambda xs: " · ".join(f"{k} {v}" for k, v in Counter(xs).items())
CAT = json.loads(re.search(r"DI_CAT=(\{.*\});", (ROOT / "assets/i18n_en.js").read_text(encoding="utf-8")).group(1))
CAT["지수 구성 종목·비중(KOSPI 200)"] = "Index constituents and weights (KOSPI 200)"
tr = lambda t: CAT.get(t, t)  # the site's string table
print(f"checklist {len(BI)} rows · impact grades:", cnt(tr(b[3]) for b in BI))
STOCK = ("종목 수", "제외", "절세", "개별 종목"); ETF = ("성과", "판정")  # group by words in the screen names (Korean data)
def group(where):
    a, b = any(k in where for k in STOCK), any(k in where for k in ETF)
    return "둘 다" if where.startswith("모든") else "개별 종목 모의" if a else "ETF 성과·판정" if b else "사실·비용 화면"
for g in ("개별 종목 모의", "ETF 성과·판정", "둘 다", "사실·비용 화면"):
    rows = [b for b in BI if group(b[2]) == g]
    GR = {"개별 종목 모의": "single-stock simulations", "ETF 성과·판정": "ETF performance and verdict", "둘 다": "both", "사실·비용 화면": "fact and cost screens"}
    print(f"  [{GR[g]}] {len(rows)} rows\n   ", ", ".join(f"{tr(b[0])} ({tr(b[3])})" for b in rows))

print(f"\ndata status table {len(D['data_status'])} rows:", cnt(tr(r[3]) for r in D["data_status"]))
cons = json.loads((C / "constituents.json").read_text(encoding="utf-8"))["cons"]; px = json.loads((C / "prices.json").read_text(encoding="utf-8"))["px"]
name = {c["code"]: c["name"] for c in cons}; two, five = {t["t"] for t in D["top"]}, set(Q["tick"])
print("rows whose test result starts with '200,':", [tr(r[0])[:28] for r in D["data_status"] if r[2].startswith("200, ")])
print(f"real counts: constituents {len(cons)} → stocks with prices {sum(c in px for c in name)} → 2-year data {D['n_received']} → all 5 years {Q['n']}")
start = {name[c]: min(px[c]) for c in name if c in px}
gone = sorted((start[n], n) for n in start if n not in five)
NM = {"달바글로벌": "Dalba Global", "LG씨엔에스": "LG CNS", "산일전기": "Sanil Electric", "HD현대마린솔루션": "HD Hyundai Marine Solution", "에이피알": "APR", "에코프로머티": "EcoPro Materials", "두산로보틱스": "Doosan Robotics", "이수스페셜티케미컬": "ISU Specialty Chemical", "OCI": "OCI", "LG에너지솔루션": "LG Energy Solution", "SK스퀘어": "SK Square"}
print(f"{len(gone)} stocks dropped from the 5-year pool (latest price start first):", ", ".join(f"{NM.get(n, n)}({d[:7]})" for d, n in reversed(gone)))
wt = {c["name"]: c["w"] for c in cons}
print(f"today's weight of the dropped stocks: {sum(wt[n] for _, n in gone) / sum(wt.values()):.1%}")

n_kr = len(SEAL["chosen"]); m = re.search(r"'(\d+)개 사전 고정", s).group(1)  # text '17 fixed in advance'
print(f"\ntext in the ETF selection row: {m} · sealed list {n_kr} + 1 benchmark = {n_kr + 1} · rows in the performance table {len(P['etf5y'])}")
