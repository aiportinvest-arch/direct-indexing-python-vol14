# 16장: 점검표(BI)와 자료 상태표(D.data_status)를 읽어 센다. 표의 숫자가 실제 자료의 수와 맞는지도 본다.
import os, sys, re, ast, json
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update/pipeline_kr/cache_kr"
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
BI = ast.literal_eval(re.search(r"const BI=(\[\[.*?\]\]);", s).group(1))
D, P, Q, SEAL = load("src_kr/data.js", "D"), load("src_kr/data2.js", "P"), load("src_kr/data4.js", "Q"), load("src_kr/seal.js", "KR_SEAL")

cnt = lambda xs: " · ".join(f"{k} {v}" for k, v in Counter(xs).items())
print(f"점검표 {len(BI)}줄 · 영향 등급:", cnt(b[3] for b in BI))
STOCK = ("종목 수", "제외", "절세", "개별 종목"); ETF = ("성과", "판정")  # 화면 이름에 든 낱말로 묶는다
def group(where):
    a, b = any(k in where for k in STOCK), any(k in where for k in ETF)
    return "둘 다" if where.startswith("모든") else "개별 종목 모의" if a else "ETF 성과·판정" if b else "사실·비용 화면"
for g in ("개별 종목 모의", "ETF 성과·판정", "둘 다", "사실·비용 화면"):
    rows = [b for b in BI if group(b[2]) == g]
    print(f"  [{g}] {len(rows)}줄\n   ", ", ".join(f"{b[0]}({b[3]})" for b in rows))

print(f"\n자료 상태표 {len(D['data_status'])}줄:", cnt(r[3] for r in D["data_status"]))
cons = json.loads((C / "constituents.json").read_text(encoding="utf-8"))["cons"]; px = json.loads((C / "prices.json").read_text(encoding="utf-8"))["px"]
name = {c["code"]: c["name"] for c in cons}; two, five = {t["t"] for t in D["top"]}, set(Q["tick"])
print("시험 결과 칸 맨 앞 '200,' 이 든 줄:", [r[2][:12] for r in D["data_status"] if r[2].startswith("200, ")])
print(f"실제 수: 구성 종목 {len(cons)} → 가격을 받은 종목 {sum(c in px for c in name)} → 2년 자료 {D['n_received']} → 5년 내내 {Q['n']}")
start = {name[c]: min(px[c]) for c in name if c in px}
gone = sorted((start[n], n) for n in start if n not in five)
print(f"5년 풀에서 빠진 {len(gone)}종목(가격 이력이 늦게 시작한 순):", ", ".join(f"{n}({d[:7]})" for d, n in reversed(gone)))
wt = {c["name"]: c["w"] for c in cons}
print(f"빠진 종목의 오늘 비중 합: {sum(wt[n] for _, n in gone) / sum(wt.values()):.1%}")

n_kr = len(SEAL["chosen"]); m = re.search(r"'(\d+)개 사전 고정", s).group(1)
print(f"\n'ETF 선정' 줄의 글자: {m}개 · 봉인 목록 {n_kr}종 + 기준 1종 = {n_kr + 1} · 성과 표에 실린 줄 {len(P['etf5y'])}")
