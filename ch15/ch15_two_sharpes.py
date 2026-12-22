# 15장: 같은 KODEX 200 의 샤프가 0.53(표), 0.85(조건 빌더), 1.30(해체 편집기)으로 다르다. 기간과 정의를 하나씩 바꿔 차이를 나눈다.
import os, sys, re, json, math
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, P = load("src_kr/data4.js", "Q"), load("src_kr/data2.js", "P")
k = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200"); RF = k["rf"]
S = np.array(Q["spy"]); r = S[1:] / S[:-1] - 1; T = len(S)
sh = lambda x, rf: (x.mean() * 52 - rf) / (x.std() * math.sqrt(52))
print(f"무위험 {RF:.2%} · 성과 표(5년 일간)의 샤프 {k['sharpe']:.2f}")
print("KODEX 200 샤프(무위험을 뺀 값 / 안 뺀 값)")
for name, a in (("5년 주간 전체", 0), ("52주 뒤부터(조건 빌더)", 52), ("최근 104주(해체 편집기)", T - 1 - 104)):
    print(f"  {sh(r[a:], RF):.2f} / {sh(r[a:], 0):.2f}  {name}, {Q['dates'][a]}부터")
a, b, c = sh(r[52:], RF), sh(r[-104:], RF), sh(r[-104:], 0)
print(f"0.85 → 1.30 의 차이 {c - a:+.2f} = 기간 {b - a:+.2f} + 정의(무위험을 안 뺌) {c - b:+.2f}")

# 스크리너 슬라이더의 끝 값: 정렬한 값의 2% 자리와 98% 자리
w = sorted(Q["w"]); n = len(w); lo, hi = w[math.floor(n * .02)], w[math.floor(n * .98)]
print(f"\n지수 내 비중 {n}개: 최소 {w[0]:.2%} 최대 {w[-1]:.2%}\n  슬라이더 끝 {lo:.2%} ~ {hi:.2%}")
out = [(Q["tick"][i], f"{v:.2%}") for i, v in enumerate(Q["w"]) if v > hi]; low = [Q["tick"][i] for i, v in enumerate(Q["w"]) if v < lo]
print("  위쪽 끝을 넘는 종목:", ", ".join(f"{n} {v}" for n, v in out), "· 아래쪽", len(low), "개")
print(f"  조건을 켜기만 해도(양 끝 그대로) 남는 종목 {sum(lo <= v <= hi for v in Q['w'])}개 / {n}개, 빠지는 비중 {sum(v for v in Q['w'] if not lo <= v <= hi):.1%}")
