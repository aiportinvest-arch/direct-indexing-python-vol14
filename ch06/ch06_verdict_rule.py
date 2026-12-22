# 6장: 저장된 샤프와 승률로 판정을 다시 내리고, 경계까지의 여유와 임계값 민감도를 센다.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
t = (Path(os.environ["AIPORT_ROOT"]) / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
base = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200")
R = [x for x in P["etf5y"] if x["sym"] != "KODEX 200"]

def verdict(x, s=0.10, w=0.60):
    d = x["sharpe"] - base["sharpe"]
    if d >= s and x["win"] >= w: return "우위"
    if d <= -s and x["win"] <= round(1 - w, 10): return "열위"
    return "구분 안 됨"

same = sum(x["verdict"].startswith(verdict(x)) for x in R)
print(f"저장된 판정과 같은 줄: {same} / {len(R)}")
print("\n샤프 차이  승률   판정        ETF")
for x in sorted(R, key=lambda x: -x["d_sharpe"]):
    print(f"  {x['d_sharpe']:+.3f}  {x['win']*100:5.1f}%  {verdict(x):<6}  {x['sym']}")

print("\n[한 조건만 채운 ETF]")
for x in R:
    a, b = x["d_sharpe"] >= .1, x["win"] >= .6; c, d = x["d_sharpe"] <= -.1, x["win"] <= .4
    if a != b: print(f"  우위 쪽: {'샤프만' if a else '승률만'}  {x['sym']}")
    if c != d: print(f"  열위 쪽: {'샤프만' if c else '승률만'}  {x['sym']}")

print("\n[임계값] 샤프 / 승률 → 우위 · 구분 안 됨 · 열위")
for s, w in ((.10, .60), (.05, .55), (.15, .65), (.10, .50), (.10, .70), (.0, .60), (.0, .50)):
    v = [verdict(x, s, w) for x in R]; tag = "  ← 등록값" if (s, w) == (.10, .60) else ""
    print(f"  ±{s:.2f} / {w*100:.0f}%·{(1-w)*100:.0f}% → {v.count('우위')} · {v.count('구분 안 됨')} · {v.count('열위')}{tag}")
up0 = [x["sym"] for x in R if verdict(x, 0, .6) == "우위"]
print("  ±0.00 / 60% 의 우위:", ", ".join(up0))

# 슬라이더 전 구간(샤프 0~0.30, 승률 50~80%)에서 등록값과 같은 개수가 나오는 칸
grid = [(s / 100, w / 100) for s in range(31) for w in range(50, 81)]
cnt = lambda s, w: tuple(sum(verdict(x, s, w) == k for x in R) for k in ("우위", "열위"))
hit = [g for g in grid if cnt(*g) == (3, 2)]
print(f"\n슬라이더 {len(grid)}칸 가운데 우위 3·열위 2 인 칸: {len(hit)}칸 ({len(hit)/len(grid):.0%})")
print(f"  그 칸들의 샤프 {min(h[0] for h in hit):.2f}~{max(h[0] for h in hit):.2f}, 승률 {min(h[1] for h in hit)*100:.0f}~{max(h[1] for h in hit)*100:.0f}%")
own = {x["sym"]: verdict(x) for x in R}
same_set = [g for g in hit if all(verdict(x, *g) == own[x["sym"]] for x in R)]
print(f"  그 가운데 ETF 이름까지 같은 칸: {len(same_set)}칸, 샤프 {min(h[0] for h in same_set):.2f}~{max(h[0] for h in same_set):.2f}, 승률 {min(h[1] for h in same_set)*100:.0f}~{max(h[1] for h in same_set)*100:.0f}%")
