# 7장: a/√N 곡선은 언제 맞고 언제 틀리나.
# 가상 시장으로 확인한다(실제 자료 아님). 종목 200개,
# 하루 수익률 = 공통 요인 + 종목 고유 요인, 씨앗 고정.
#  가: 동일 비중 지수, 무작위 N개를 같은 금액으로
#  나: 쏠린 비중 지수, 큰 순서로 N개 (화면과 같은 규칙)
#  다: 나와 같되 지수 비중은 가격을 따라 움직이고
#      나는 끝날 비중을 고정
import numpy as np

rng = np.random.default_rng(7)
M, T = 200, 484                # 종목 수, 거래일 수(약 2년)
common = rng.normal(0, 0.012, T)
own = rng.normal(0, 0.020, (T, M))
R = common[:, None] + own      # 가상 일간 수익률
NS = [10, 20, 30, 50, 75, 100, 125, 150, 175, 200]

def te(a, b):
    return (a - b).std(ddof=1) * np.sqrt(252) * 100

def fit(v):                    # 화면의 aFit: te·√N 의 평균
    a = np.mean([x * np.sqrt(n) for x, n in zip(v, NS)])
    return a, [a / np.sqrt(n) for n in NS]

# 가) 동일 비중 지수, 무작위 N개. 뽑기 200번의 평균
eq = R.mean(axis=1); A = []
for n in NS:
    pick = [rng.choice(M, n, replace=False) for _ in range(200)]
    A.append(np.mean([te(R[:, k].mean(axis=1), eq) for k in pick]))

# 나) 쏠린 비중: 끝날 비중이 순위의 멱함수. 큰 순서로 N개
w = (np.arange(1, M + 1) ** -1.35); w /= w.sum()
idx_fixed = R @ w
top = lambda n: R[:, :n] @ (w[:n] / w[:n].sum())
B = [te(top(n), idx_fixed) for n in NS]

# 다) 지수는 주식 수 고정(비중이 움직임), 나는 끝날 비중 고정
level = np.cumprod(1 + R, axis=0)
sh = w / level[-1]
v = np.r_[sh.sum(), level @ sh]
idx_float = v[1:] / v[:-1] - 1
C = [te(top(n), idx_float) for n in NS]

print(f"가상 지수: 상위 2종목 {w[:2].sum() * 100:.1f}%,",
      f"유효 종목 수 {1 / (w ** 2).sum():.1f}")
fa, fb, fc = fit(A), fit(B), fit(C)
print("  N | 가 계산  a/√N | 나 계산  a/√N | 다 계산  a/√N")
for i, n in enumerate(NS):
    print(f"{n:>3}", *(f"| {x[i]:>7.2f} {y[1][i]:>5.2f}"
                      for x, y in ((A, fa), (B, fb), (C, fc))))
print(f"a: 가 {fa[0]:.1f}, 나 {fb[0]:.1f}, 다 {fc[0]:.1f}")
own_te = 0.020 * np.sqrt(252) * 100
th = [own_te * np.sqrt(1 / n - 1 / M) for n in (10, 100)]
print("가의 이론값 σ√252·√(1/N−1/M):",
      f"N=10 {th[0]:.2f}, N=100 {th[1]:.2f}")
print(f"200개를 다 담으면: 가 {A[-1]:.2f}, 나 {B[-1]:.2f},",
      f"다 {C[-1]:.2f}")
