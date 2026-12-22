# 4장: 끝 값은 시작 주에 얼마나 매여 있나. 끝은 그대로 두고 시작만 26주씩 옮긴다.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
t = (Path(os.environ["AIPORT_ROOT"]) / "src_kr" / "data2.js").read_text(encoding="utf-8")
S = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))["series"]
B, D = "KODEX 200", S["KODEX 200"]["d"]
at = {s: dict(zip(v["d"], v["g"])) for s, v in S.items()}      # 날짜로 맞춘다(번호로 맞추지 않는다)
end = D[-1]

print("시작 주     KODEX 200  로우볼   KODEX 200 보다 큰 ETF")
for i in range(0, len(D) - 13, 26):
    d = D[i]; grow = {s: at[s][end] / at[s][d] for s in S if d in at[s]}
    won = sum(v > grow[B] for s, v in grow.items() if s != B)
    print(f"{d}   {grow[B]*1000:6,.0f}원 {grow['TIGER 로우볼']*1000:6,.0f}원   {won:2d} / {len(grow) - 1}")

# 모든 시작 주를 다 세면
cnt = sum(at["TIGER 로우볼"][end] / at["TIGER 로우볼"][d] > at[B][end] / at[B][d] for d in D[:-1])
print(f"\n시작 주 {len(D) - 1}개 가운데 로우볼 끝 값이 더 큰 주: {cnt}개 ({cnt / (len(D) - 1):.0%})")
ahead = [d for d in D if at["TIGER 로우볼"][d] > at[B][d]]
print(f"2021-11-26 에 함께 출발했을 때 로우볼 선이 위에 있던 주: {len(ahead)}개, 마지막은 {ahead[-1]}")
