# 14장: 계좌 크기별 화면(23)의 온주 내림을 저장된 비중·가격(D.top)으로 다시 계산하고 계좌를 키워 본다.
import os, sys, re, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch14/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads(re.search(r"const D=(\{.*\});", (ROOT / "src_kr/data.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350
def won(v): return re.sub(r"\.?0+$", "", f"{v / 1e8:.2f}") + "억 원" if v >= 1e8 else f"{int(v / 1e4 + 0.5):,}만 원"

def whole(a, N):  # kr_screens.js:119 과 같은 식
    T = D["top"][:N]; sw = sum(t["w"] for t in T); held = dev = 0; zero = []
    for t in T:
        sh = math.floor(a * t["w"] / sw / t["px"]); v = sh * t["px"]
        held += v; dev += abs(t["w"] / sw - v / a)
        if sh == 0: zero.append(t)
    cash = a - held
    return (dev + cash / a) / 2, cash, zero

print(f"자료 기준일 {D['asof']} · 비중 상위 {len(D['top'])}개 · 가격은 원화 종가 ÷ {FX}")
a = round(math.exp(10.3)); dev, cash, zero = whole(a, 50)
print(f"처음 값: 슬라이더 10.3 → exp = {a:,}달러 = {won(a * FX)}, 50종목")
print(f"  목표 이탈 {dev * 100:.1f}% · 남는 현금 {won(cash * FX)} · 살 수 없는 종목 {len(zero)}개")
print(f"  이탈과 현금 비율의 차 = {abs(dev - cash / a):.2e}  (내림만 하므로 둘은 같다)")
sw = sum(t["w"] for t in D["top"][:50])
print("  못 사는 종목 가운데 목표 금액이 큰 셋:")
for t in sorted(zero, key=lambda t: -t["w"])[:3]:
    print(f"    {t['t']}: 목표 {a * t['w'] / sw * FX:,.0f}원 < 1주 {t['px'] * FX:,.0f}원")

print("\n계좌를 키우면(50종목)")
for x in (8.5, 9.5, 10.3, 11.5, 12.5, 13.7):
    A = round(math.exp(x)); d, c, z = whole(A, 50)
    print(f"  {won(A * FX):>9}  이탈 {d * 100:5.1f}%  현금 {won(c * FX):>7}  못 사는 종목 {len(z):>2}개")
print("\n4,014만 원에서 종목 수를 바꾸면")
for N in (10, 20, 30, 50, 75, 100):
    d, c, z = whole(a, N); print(f"  {N:>3}종목  이탈 {d * 100:5.1f}%  못 사는 종목 {len(z):>2}개")

def least(N, goal):  # 목표 이탈이 goal 이하로 '계속' 머무는 가장 작은 계좌(간격 0.05)
    grid = [round(8.5 + 0.05 * k, 2) for k in range(105)]
    bad = [x for x in grid if whole(round(math.exp(x)), N)[0] > goal]
    return won(round(math.exp(max(bad) + 0.05)) * FX) if bad and max(bad) < 13.65 else "범위 밖"
print("\n이탈을 5% 아래로 묶는 계좌")
for N in (10, 30, 50, 100): print(f"  {N:>3}종목: {least(N, 0.05)}")
