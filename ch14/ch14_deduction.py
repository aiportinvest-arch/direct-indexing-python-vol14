# 14장: 해외주식 공제 식 두 곳(kr_panels.js:50, kr_screens5.js:118)이 같은지 맞춰 보고, 손실 매도가 줄이는 세금의 모양을 본다. 가상 입력만 쓴다.
def panels(G, L):  # 19번 화면: 손익통산 → 250만 원 공제 → 22%
    tx = max(0, G - L - 250); t0 = max(0, G - 250); return tx, tx * 0.22, t0 * 0.22
def korean(x):  # 25번 화면: 순이익 → 250만 원 공제 → 22%
    tx = max(0, x - 250); return tx, tx * 0.22

diff = sum(abs(panels(G, L)[1] - korean(max(0, G - L))[1]) > 1e-9 for G in range(0, 5001, 50) for L in range(0, 3001, 50))
print("두 식이 어긋난 칸:", diff, "/", 101 * 61)

print("\n이익  손실  과세대상   세액   준 세액  손실 1만 원당")
for G, L in ((1500, 500), (1500, 0), (400, 500), (400, 150), (400, 1000), (200, 500), (5000, 3000)):
    tx, t, t0 = panels(G, L); cut = t0 - t
    print(f"{G:>5} {L:>5} {tx:>8} {t:>7.1f} {cut:>8.1f} {'' if not L else f'{cut / L:>12.3f}'}")

print("\n공제를 넘는 손실은 그해에 쓸 곳이 없다(이익 1,500만 원)")
for L in (0, 500, 1000, 1250, 1500, 3000):
    t0, t = panels(1500, L)[2], panels(1500, L)[1]; print(f"  손실 {L:>5}만 원 → 준 세액 {t0 - t:.0f}만 원")

print("\n공제 250만 원과 270만 원(전환 비용 화면의 칸)의 차이")
for G in (200, 260, 1000, 27000):
    a, b = max(0, G - 250) * 0.22, max(0, G - 270) * 0.22; print(f"  이익 {G:>6,}만 원: {a:,.1f}만 / {b:,.1f}만  차이 {a - b:.1f}만 원")
