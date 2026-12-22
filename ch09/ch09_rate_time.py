# 9장: 화면이 '시점차 무시'라고 적은 부분을 따로 계산한다.
# 가상 시장이며 실제 성과가 아니다.
#  1) 줄인 세금을 받은 달부터 굴린다면 순효과는 얼마가 되나
#  2) 씨앗 300개에서 확정 손실이 얼마나 흔들리나
#  3) 손실 매도 기준을 바꾸면 무엇이 늘고 무엇이 주나
from ch09_sim_port import sim, won

def later_value(o, rl, rc, g):   # 끝날 기준 금액
    M, q = len(o["path"]), (1 + g / 100) ** (1 / 12)
    grown = sum(x * rl / 100 * q ** (M - 1 - k)   # 복리로 굴린
                for k, x in enumerate(o["path"]))  # 줄인 세금
    return grown - o["loss"] * rc / 100 - o["cost"]

o = sim()
print("굴리는 수익률별 순효과")
for g in (0, 2, 4, 7):
    a, b = (won(later_value(o, *r, g)) for r in ((22, 22), (32, 20)))
    print(f"  연 {g}%: 세율 22%/22% {a}, 32%/20% {b}")
lo, hi = 0.0, 7.0
for _ in range(50):
    mid = (lo + hi) / 2
    if later_value(o, 22, 22, mid) > 0: hi = mid
    else: lo = mid
print(f"22%/22% 에서 매매비용을 메우는 굴림 수익률 {hi:.2f}%")
x = o["cost"] / o["loss"] * 100
print(f"시점차를 빼면 매매비용을 메우는 세율 차이 {x:.2f}%p")

S = sorted(sim(seed=s)["loss"] for s in range(1, 301))
at = lambda p: S[round(p * (len(S) - 1))]
print("\n씨앗 1~300 의 확정 손실")
for ko, p in (("최소", 0), ("하위 10%", .1), ("중앙", .5),
              ("상위 10%", .9), ("최대", 1)):
    print(f"  {ko} {won(at(p))}")
more = sum(x > o["loss"] for x in S)
print(f"  처음 씨앗 7의 {won(o['loss'])}보다 큰 씨앗 {more}개")

print("\n손실 매도 기준별 씨앗 1~100 평균")
for thr in (2, 5, 10, 20):
    R = [sim(thr=thr, seed=s) for s in range(1, 101)]
    n, L, C = (sum(r[k] for r in R) / 100
               for k in ("sells", "loss", "cost"))
    print(f"  {thr:>2}%: 매도 {n:.0f}회, 손실 {won(L)}, 비용 {won(C)},",
          f"비용/손실 {C / L * 100:.2f}%")
