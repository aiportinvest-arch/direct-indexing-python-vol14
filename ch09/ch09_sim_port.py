# 9장: 화면의 절세 매도 모의 sim() 을 파이썬으로 옮긴다.
# 난수로 만든 가상 시장이며 실제 성과가 아니다.
# 금액은 달러로 계산하고 1,350원을 곱해 적는다.
import math

U32 = 0xFFFFFFFF

def rng(a):               # 화면의 rng(): 32비트 정수 연산 그대로
    a &= U32
    def draw():
        nonlocal a
        a = (a + 0x6D2B79F5) & U32
        t = ((a ^ a >> 15) * (1 | a)) & U32
        t = ((t + (((t ^ t >> 7) * (61 | t)) & U32)) & U32) ^ t
        return (t ^ t >> 14) / 4294967296
    return draw

def gauss(r):             # 박스-뮬러 변환
    u = 0
    while not u: u = r()
    v = r()
    return math.sqrt(-2 * math.log(u)) * math.cos(6.283185307 * v)

def sim(A=200000, Y=8, thr=5, rl=22, rc=22, bp=5,
        mv=16, iv=25, mu=7, seed=7, wash=True):
    thr, rl, rc, cb = thr / 100, rl / 100, rc / 100, bp / 1e4
    n, r, year = 60, rng(seed * 9973), math.sqrt(12)
    m_, sm, si = mu / 100 / 12, mv / 100 / year, iv / 100 / year
    sh, basis, px = [A / n / 100] * n, [100.0] * n, [100.0] * n
    sub, sv = [0] * n, [0.0] * n
    cum = cost = 0.0; sells = 0; path = []
    for _ in range(Y * 12):
        mk = m_ + sm * gauss(r)           # 이번 달 시장 수익률
        for i in range(n):
            px[i] *= 1 + mk + si * gauss(r) * 0.9
            if sub[i] > 0:                # 대체 보유: 시장만 따라감
                sv[i] *= 1 + mk; sub[i] -= 1
                if sub[i] == 0:
                    sh[i], basis[i] = sv[i] / px[i], px[i]
                    sv[i] = 0.0
        before = cum
        for i in range(n):
            if sub[i] or sh[i] <= 0: continue
            if px[i] / basis[i] - 1 <= -thr:
                got = sh[i] * px[i]
                cost += got * cb * 2; sells += 1
                if wash:
                    cum += (basis[i] - px[i]) * sh[i]
                    sv[i], sub[i], sh[i] = got, 1, 0
        path.append(cum - before)         # 달마다 확정한 손실
    return dict(loss=cum, tax=cum * rl, later=cum * rc,
                cost=cost, net=cum * rl - cum * rc - cost,
                sells=sells, path=path)

def won(x):               # 화면의 krwFmt
    v = abs(x) * 1350; s = "-" if x < 0 else ""
    big = f"{v / 1e8:.2f}".rstrip("0").rstrip(".")
    small = f"{int(v / 1e4 + 0.5):,}만 원"
    return s + (big + "억 원" if v >= 1e8 else small)

if __name__ == "__main__":
    print("공제/청산  줄인 세금    늘 세금      비용      순효과")
    for rl, rc in ((0, 0), (22, 22), (32, 20), (30, 20)):
        o = sim(rl=rl, rc=rc)
        cells = [won(o[k]) for k in ("tax", "later", "cost", "net")]
        print(f" {rl:>2}%/{rc:>2}%", *(" " * (11 - len(
            c.encode("cp949"))) + c for c in cells))
    o = sim()
    print(f"네 줄 모두 확정 손실 {won(o['loss'])}, 매도 {o['sells']}회")
    print("해마다 확정한 손실(만 원):", ", ".join(
        won(sum(o["path"][k:k + 12]))[:-3] for k in range(0, 96, 12)))
    print("\n씨앗만 바꾸면 (22%/22%)")
    for s in range(7, 13):
        o = sim(seed=s)
        print(f"  씨앗 {s:>2}: 매도 {o['sells']:>3}회, 손실",
              f"{won(o['loss'])}, 순효과 {won(o['net'])}")
    o = sim(wash=False)
    print(f"\n규칙 무시: 매도 조건 충족 {o['sells']:,}회, 손실",
          f"{won(o['loss'])},\n  매매비용 {won(o['cost'])},",
          f"순효과 {won(o['net'])}")
