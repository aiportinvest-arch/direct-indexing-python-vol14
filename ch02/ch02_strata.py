# 2장: 층화 표본의 자리 배분. 'N=50' 이라고 적힌 줄이 실제로는 몇 종목인지 업종별로 센다.
import os, sys, json
from pathlib import Path
from collections import defaultdict

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load_js(f):
    s = (ROOT / "src_kr" / f).read_text(encoding="utf-8"); return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";").replace("NaN", "null"))
D, P = load_js("data.js"), load_js("data2.js")
C = ROOT / "update" / "pipeline_kr" / "cache_kr"
cons = json.loads((C / "constituents.json").read_text(encoding="utf-8"))["cons"]
px = json.loads((C / "prices.json").read_text(encoding="utf-8"))["px"]

# 2년 창의 95% 이상 가격이 있는 종목만 남긴다(배치 27줄의 thresh)
days = sorted({d for s in px.values() for d in s}); last = days[-1]
start = f"{int(last[:4]) - 2}{last[4:]}"; win = [d for d in days if d >= start]
keep = [c for c in cons if sum(d in px[c["code"]] for d in win) >= int(len(win) * 0.95)]
have = defaultdict(int); tot = sum(c["w"] for c in keep); sw = defaultdict(float)
for c in keep: have[c["sector"]] += 1; sw[c["sector"]] += c["w"] / tot
print(f"계산 종목 {len(keep)}개, 업종 {len(sw)}개 (자료의 n_received {D['n_received']})")

NS = (20, 50, 100, 150)
print("\n배분된 자리→실제로 담은 수")
print(f"{'업종':<6}{'비중':>5}{'종목':>4}" + "".join(f"{'N=' + str(n):>8}" for n in NS))
got = {n: 0 for n in NS}; lost = {n: 0 for n in NS}
for s in sorted(sw, key=lambda s: -sw[s]):
    row = ""
    for n in NS:
        k = max(1, int(round(n * sw[s]))); real = min(k, have[s]); got[n] += real; lost[n] += k - real
        row += f"{str(k) + '→' + str(real):>8}"
    print(f"{s:<6}{sw[s] * 100:>5.1f}%{have[s]:>4}{row}")
print(f"{'합계':<6}{'':>6}{sum(have.values()):>4}" + "".join(f"{got[n]:>8}" for n in NS))
print("저장된 n_strat:", [r["n_strat"] for r in P["repl"]], "→ 다시 센 값과", "같음" if [r["n_strat"] for r in P["repl"]] == [got[n] for n in NS] else "다름")
print("종목이 모자라 버린 자리:", [lost[n] for n in NS])

# 같은 '실제 종목 수' 에서 견주기: 층화 N=50(40종목) 은 상위 몇 개와 견줘야 하나
r = {x["N"]: x for x in P["repl"]}
print(f"\n표의 'N=50' 줄: 상위 N개 50종목 {r[50]['top']}%, 층화 {r[50]['n_strat']}종목 {r[50]['strat']}%")
print(f"표의 'N=150' 줄: 상위 N개 150종목 {r[150]['top']}%, 층화 {r[150]['n_strat']}종목 {r[150]['strat']}%")
