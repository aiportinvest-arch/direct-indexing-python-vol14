# 1장: 종목 수 화면의 '온주만 살 때 목표 이탈'(kr_screens5.js:222)을 파이썬으로 다시 돌린다.
# 상위 100종목 표 D.top(원화 종가 ÷ 1350 = 달러 가격)을 쓰고, 재생기(_rp)가 처음 그릴 때
# 계좌 크기 슬라이더를 어디로 옮기는지(kr_screens5.js:211·224-225)도 같은 식으로 따라간다.
import os, sys, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def load_js(p):
    s = p.read_text(encoding="utf-8"); s = s[s.index("=") + 1:].rstrip().rstrip(";")
    return json.loads(s.replace("NaN", "null"))
D = load_js(ROOT / "src_kr" / "data.js")

def krw(usd):  # 화면의 usd() 변환과 같은 표시
    v = usd * 1350
    return (f"{v / 1e8:.2f}".rstrip("0").rstrip(".") + "억 원") if v >= 1e8 else f"{round(v / 1e4):,}만 원"

def hw(slider, n_i):
    """kr_screens5.js:222 와 같은 식. 돌려주는 값: 계좌(달러), 이탈, 남는 현금(달러), 0주 종목 수"""
    b = D["by_N"][n_i]; a = round(math.exp(slider))
    T = D["top"][:min(100, b["N"])]; sw = sum(t["w"] for t in T)
    held = dev = 0.0; zero = 0
    for t in T:
        sh = math.floor(a * t["w"] / sw / t["px"])
        held += sh * t["px"]; dev += abs(t["w"] / sw - sh * t["px"] / a); zero += sh == 0
    return a, (dev + (a - held) / a) / 2, a - held, zero

# 1) 재생기가 처음 그릴 때 슬라이더 값: min 8.5, max 13.7, step 0.05, 20칸
mn, mx, st, steps, v0 = 8.5, 13.7, 0.05, 20, 10.3
start = round((v0 - mn) / (mx - mn) * (steps - 1))
snap = mn + round((mx - mn) * start / (steps - 1) / st) * st
print(f"HTML 기본값 {v0} → 재생 위치 {start}/{steps - 1} 칸 → 슬라이더 {snap:.2f}")

# 2) 기본 N=50(value=3)에서 두 값
for s in (v0, round(snap, 2)):
    a, dev, cash, zero = hw(s, 3)
    print(f"  슬라이더 {s:.2f}: 계좌 {a:,}달러 = {krw(a)}, 목표 이탈 {dev * 100:.1f}% ({dev * 100:.2f}%)")

# 3) 계좌 크기와 종목 수를 바꿔 가며
print(f"\n{'슬라이더':>6} {'계좌':>9} {'N':>4} {'목표 이탈':>8} {'남는 현금':>9} {'0주':>5}")
for s, i in ((9.9, 3), (10.4, 1), (10.4, 3), (10.4, 5), (11.0, 3), (12.0, 3), (13.7, 3)):
    a, dev, cash, zero = hw(s, i)
    print(f"{s:>8.2f} {krw(a):>9} {D['by_N'][i]['N']:>4} {dev * 100:>8.2f}% {krw(cash):>9} {zero:>5}개")

# 4) 1주 가격이 큰 종목 다섯 (원화로 다시 곱함)
big = sorted(D["top"][:50], key=lambda t: -t["px"])[:5]
print("\n상위 50종목 중 1주 가격 큰 다섯:", ", ".join(f"{t['px'] * 1350:,.0f}원" for t in big))
print(f"상위 50종목 각 1주씩 사는 데 드는 돈: {krw(sum(t['px'] for t in D['top'][:50]))}")
