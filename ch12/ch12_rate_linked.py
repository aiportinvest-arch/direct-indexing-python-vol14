# 12장: 절세 이점을 상수(xDi)로 더하는 대신 '확정 손실 × 세율'에서 끌어내고, 낮아진 취득가를 끝까지 들고 가 본다.
# 가상 입력만 쓴다(가격 수익률 6%, 배당 1.5%, 15년, 보수는 화면 기본값). 실제 성과가 아니다.
def run(rl, rc, h, fade=0.0, Y=15, r=.06, d=.015, td=.15, fee=.002, const=None):
    """해마다 평가액의 h 를 손실로 확정해 rl 만큼 세금을 줄이고 다시 투자한다. 확정 손실만큼 취득가가 낮아진다."""
    val = basis = 1.0
    for y in range(Y):
        dist = val * d; tax = dist * td; g = val * (r + d - fee + (const or 0))
        loss = 0 if const is not None else val * h * (1 - fade) ** y
        val += g - tax + loss * rl
        basis += dist - tax - loss + loss * rl  # 줄인 세금은 새 취득가로 다시 들어간다
    return val - max(0, val - basis) * rc

def equal_const(target, rc, Y=15):
    """같은 세후 금액을 내는 상수 이점(화면의 xDi)"""
    lo, hi = -.02, .05
    for _ in range(60):
        m = (lo + hi) / 2; lo, hi = (m, hi) if run(0, rc, 0, Y=Y, const=m) < target else (lo, m)
    return round(m * 100, 6) + 0

CASES = (("국내  0/0 ", 0, 0), ("해외 22/22", .22, .22), ("미국 32/20", .32, .20))
print("같은 세후 금액을 내는 연 상수 이점(xDi 와 같은 단위), 15년")
print("세율         손실 5%씩   해마다 30%씩 감소")
for nm, rl, rc in CASES:
    print(f"{nm}{equal_const(run(rl, rc, .05), rc):>10.2f}%{equal_const(run(rl, rc, .05, .30), rc):>15.2f}%")
print("\n세후 금액이 지수 ETF(보수 0.05%)보다 큰가(감소하는 경우)")
for nm, rl, rc in CASES:
    print(f"{nm}{(run(rl, rc, .05, .30) / run(0, rc, 0, fee=.0005) - 1)*100:>+10.2f}%")
print("\n기간을 바꾸면(감소하는 경우)")
for nm, rl, rc in CASES:
    print(nm, "  ".join(f"{Y}년 {equal_const(run(rl, rc, .05, .30, Y=Y), rc, Y):.2f}%" for Y in (5, 15, 30)))
