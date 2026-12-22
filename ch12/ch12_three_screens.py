# 12장: 비용 후 우위 소멸·세 방식 비교·세후 시나리오의 식을 파이썬으로 옮겨 처음 값과 세율 칩 값으로 돌린다.
# 세 화면 모두 배치 자료를 읽지 않으므로 사이트 소스 없이도 실행된다.
FX = 1350

def won(x, sign=False):
    v = abs(x) * FX; s = f"{v/1e8:.2f}억" if v >= 1e8 else f"{v/1e4:,.0f}만"
    return ("-" if x < 0 else "+" if sign else "") + s

def net(a, p, f, e):  # assets/kr_screens.js:115
    """절세 이점, 세전 차이, 제공 보수, 지수 ETF 보수(모두 연 %) → 순이점, 손익분기 보수"""
    return a + p - f + e, a + p + e

def three(A=200000, Y=10, M=7, e1=.05, e2=.6, x=0, e3=.2, t=.3, d=.1):  # src/index.html:230-232
    cost = {"지수 ETF": -e1, "액티브 ETF": x - e2, "다이렉트": -e3 + t - d}
    return {k: (c, A * (1 + (M + c) / 100) ** Y) for k, c in cost.items()}

def after_tax(tl, adv=.4, A=200000, Y=15, r=6, d=1.5, td=15, ac=.5, df=.2, e1=.05, e2=.6):  # assets/kr_screens.js:124-125
    def calc(fee, extra, ad):
        val = basis = A
        for _ in range(Y):
            dist = val * (d + extra) / 100; tax = dist * td / 100
            val = val + val * (r + d - fee + ad) / 100 - tax; basis += dist - tax
        return val - max(0, val - basis) * tl / 100
    return calc(e1, 0, 0), calc(e2, ac, 0), calc(df, 0, adv)

n, be = net(.4, -.5, .3, .05)
print(f"비용 후 우위 소멸: 순이점 {n:+.2f}%, 손익분기 보수 {be:+.2f}%")
print("  세전 차이별 손익분기 보수(ETF 보수 0.05%)")
print("  세전 차이   이점 0.4%   이점 0.8%   이점 1.2%")
for p in (0, -.25, -.5, -1):
    print(f"  {p:>7.2f}%" + "".join(f"{net(a, p, 0, .05)[1]:>+11.2f}%" for a in (.4, .8, 1.2)))

print("\n세 방식 비교, 처음 값(2.7억 원·10년·연 7%)")
R = three(); base = R["지수 ETF"][1]
for k, (c, v) in R.items(): print(f"  {k}: 연 {round(c, 9) + 0:+.2f}%p → {won(v)}(지수 ETF 대비 {won(v - base, True)})")
v = three(t=.4)["다이렉트"]; print(f"  절세 이득만 0.4 로 맞추면 다이렉트 {v[0]:+.2f}%p → {won(v[1] - base, True)}")

print("\n세후 시나리오(2.7억 원·15년): 다이렉트 - 지수 ETF")
print("  장기 세율          이점 0.4%    이점 0%   지수 ETF 세후")
for nm, tl in (("0% (국내 칩)", 0), ("20%(미국 칩)", 20), ("22%(해외 칩)", 22)):
    i, _, c = after_tax(tl); z = after_tax(tl, adv=0)[2]
    print(f"  {nm:<12}{won(c - i, True):>12}{won(z - i, True):>11}{won(i):>12}")
i, b, c = after_tax(22); print(f"  22%일 때: 액티브 {won(b)}({won(b - i, True)}), 다이렉트 {won(c)}")

print("\n두 방식의 세후 금액이 같아지는 절세 이점(이분법)")
for tl in (0, 22):
    out = []
    for Y in (5, 15, 30):
        lo, hi = 0., 2.
        for _ in range(60):
            m = (lo + hi) / 2; i, _, c = after_tax(tl, adv=m, Y=Y); lo, hi = (m, hi) if c < i else (lo, m)
        out.append(f"{Y}년 {m:.3f}%")
    print(f"  장기 세율 {tl:>2}%: " + ", ".join(out))
