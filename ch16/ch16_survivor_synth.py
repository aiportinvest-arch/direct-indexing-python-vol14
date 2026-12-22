# 16장: 폐지 종목이 빠지면 얼마나 좋아 보이나. 답을 아는 가상 시장을 만들어 잰다. 실제 종목·실제 성과와 무관하다.
import math, random, statistics as st

def market(seed, n=200, years=5, mu=0.06, vol=0.40, floor=0.35):
    """n개 종목의 주간 가격. 시작값의 floor 배 아래로 내려가면 그 주에 폐지되어 더는 거래되지 않는다."""
    r = random.Random(seed); m = (mu - vol ** 2 / 2) / 52; s = vol / math.sqrt(52); out = []
    for _ in range(n):
        p, alive = 1.0, True
        for _ in range(52 * years):
            p *= math.exp(m + s * r.gauss(0, 1))
            if p < floor: alive = False; break
        out.append((p, alive))
    return out

cagr = lambda x, y=5: x ** (1 / y) - 1
rows = []
for seed in range(200):  # 가상 시장 200개
    M = market(seed); full = st.mean(p for p, _ in M); surv = [p for p, a in M if a]
    top = sorted(surv, reverse=True)[:len(surv) // 2]  # 살아남은 종목 가운데 오늘 큰 절반 = 오늘 지수에 든 종목 흉내
    rows.append((1 - len(surv) / len(M), cagr(full), cagr(st.mean(surv)), cagr(st.mean(top))))
avg = [st.mean(c) for c in zip(*rows)]
print("가상 시장 200개 평균(종목 200개, 5년, 기대수익 연 6%, 변동성 연 40%)")
print(f"  5년 안에 폐지된 비율            {avg[0]:.1%}")
print(f"  처음 200종목을 모두 산 진짜 수익  연 {avg[1]:.1%}")
print(f"  살아남은 종목만 본 수익          연 {avg[2]:.1%}  (생존 편향 {100 * (avg[2] - avg[1]):+.1f}%p)")
print(f"  그 가운데 오늘 큰 절반만 본 수익  연 {avg[3]:.1%}  (선행 편향까지 {100 * (avg[3] - avg[1]):+.1f}%p)")
print("\n변동성이 커지면 생존 편향도 커진다")
for vol in (0.20, 0.30, 0.40, 0.50):
    d = []
    for seed in range(60):
        M = market(seed, vol=vol); surv = [p for p, a in M if a]; d.append((1 - len(surv) / len(M), cagr(st.mean(surv)) - cagr(st.mean(p for p, _ in M))))
    print(f"  변동성 {vol:.0%}: 폐지 {st.mean(x[0] for x in d):5.1%}, 생존 편향 {100 * st.mean(x[1] for x in d):+.1f}%p")
