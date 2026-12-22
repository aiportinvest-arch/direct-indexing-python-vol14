# 11장: 온주(1주 단위) 매수의 목표 이탈을 화면 함수 r4 와 같은 식으로 다시 계산하고,
# 버린 대안(남은 현금으로 한 주씩 더 사기)을 넣으면 이탈이 얼마나 줄어드는지 잰다.
import os, sys, json, re, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads(re.search(r"const D\s*=\s*(\{.*\});", (ROOT / "src_kr" / "data.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350
won = lambda x: f"{x*FX/1e8:.2f}억" if x * FX >= 1e8 else f"{x*FX/1e4:,.0f}만"

def buy(a, N, topup=False):
    """계좌 a(달러), 상위 N종목. 이탈 = (비중 차이의 합 + 현금 비율) / 2 — src/index.html:209-213 과 같은 식"""
    T = D["top"][:N]; sw = sum(t["w"] for t in T); tgt = [a * t["w"] / sw for t in T]; px = [t["px"] for t in T]
    sh = [math.floor(g / p) for g, p in zip(tgt, px)]; cash = a - sum(s * p for s, p in zip(sh, px))
    while topup:  # 살 수 있는 종목 중 이탈이 가장 많이 줄어드는 것을 한 주 더
        best = min(((abs(tgt[i] - (sh[i] + 1) * px[i]) - abs(tgt[i] - sh[i] * px[i]) - px[i], i) for i in range(N) if px[i] <= cash), default=(0, None))
        if best[1] is None or best[0] >= -1e-9: break
        sh[best[1]] += 1; cash -= px[best[1]]
    dev = (sum(abs(g - s * p) for g, s, p in zip(tgt, sh, px)) / a + cash / a) / 2
    return dev, cash, sum(s == 0 for s in sh), sh

print(f"기준일 {D['asof']}, 비중 상위 {len(D['top'])}종목, 1달러 = {FX:,}원")
a0 = round(math.exp(9.9)); dev, cash, zero, sh = buy(a0, 50)
print(f"첫 상태: 계좌 {won(a0)} 원, 50종목 → 이탈 {dev*100:.2f}%")
print(f"  현금 {won(cash)} 원({cash/a0*100:.2f}%), 살 수 없는 종목 {zero}개")
T = D["top"][:50]; sw = sum(t["w"] for t in T); gap = sorted(((t["w"] / sw - s * t["px"] / a0, t["t"], t["px"]) for t, s in zip(T, sh)), reverse=True)
for g, n, p in gap[:4]: print(f"    모자란 비중 {g*100:.2f}%p: {n}(1주 {won(p)} 원)")
print("\n슬라이더  계좌  온주 이탈  못 삼 | 한 주씩 더  현금")
for s in (8.5, 9.5, 9.9, 10.5, 11.0, 12.0, 13.1):
    a = round(math.exp(s)); d1, c1, z1, _ = buy(a, 50); d2, c2, z2, _ = buy(a, 50, True)
    assert abs(d1 - c1 / a) < 1e-12  # 온주 내림만 하면 이탈과 현금 비율이 같다
    print(f"{s:<5}{won(a):>8}{d1*100:>9.2f}%{z1:>6}개 |{d2*100:>9.2f}%{c2/a*100:>7.2f}%")
print("\n종목 수를 바꾸면(계좌 2,691만 원 / 2.20억 원, 온주만)")
for N in (10, 20, 30, 50, 75, 100):
    x, y = buy(a0, N), buy(round(math.exp(12)), N)
    print(f"  N={N:<4}{x[0]*100:>7.2f}% (못 사는 종목 {x[2]:>2}개)  /{y[0]*100:>6.2f}% ({y[2]}개)")
print("\n이 금액부터는 이탈이 기준을 다시 넘지 않는다(50종목)")
grid = [round(math.exp(8.5 + k / 100)) for k in range(0, 521)]
for lim in (0.10, 0.05, 0.02, 0.01):
    over = [k for k, a in enumerate(grid) if buy(a, 50)[0] > lim]
    print(f"  {lim*100:>4.0f}% 이하: " + (f"{won(grid[over[-1]+1])} 원부터" if over[-1] + 1 < len(grid) else "범위 안에 없음"))
d23, c23, z23, _ = buy(round(math.exp(10.3)), 50)
print(f"\n'계좌 크기별' 화면의 첫 상태({won(round(math.exp(10.3)))} 원)")
print(f"  이탈 {d23*100:.1f}%, 현금 {won(c23)} 원, 못 사는 종목 {z23}개")
