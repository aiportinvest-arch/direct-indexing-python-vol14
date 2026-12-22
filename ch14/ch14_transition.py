# 14장: 전환 비용 화면(26)의 식을 옮겨 저장된 프리셋 값으로 돌리고, 슬라이더 간격·할인·햇수가 결론을 어떻게 바꾸는지 본다.
import os, sys, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch14/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
p = (ROOT / "assets/kr_panels.js").read_text(encoding="utf-8")
FX = 1350
won = lambda v: f"{int(v * FX / 1e4 + 0.5):,}만 원"

def slider(i):  # <input type="range" id=... min max step value>
    t = re.search(rf'<input type="range" id="{i}"([^>]*)>', s).group(1)
    g = dict(re.findall(r'(\w+)="([^"]*)"', t)); return {k: float(g.get(k, 1)) for k in ("min", "max", "step", "value")}
def snap(v, sl):  # 브라우저는 값을 (최소 + 간격×k)로 맞춘다
    k = int((v - sl["min"]) / sl["step"] + 0.5); return min(sl["max"], max(sl["min"], sl["min"] + k * sl["step"]))
def tax(V, B, t, Y, r, E):  # kr_screens.js:137
    lump = max(0, max(0, V - B) - E) * t; rem, remB, per = V, B, []
    for y in range(Y):
        f = 1 / (Y - y); sell = rem * f; g = max(0, sell - remB * f); per.append(max(0, g - E) * t)
        remB *= 1 - f; rem = (rem - sell) * (1 + r)
    return lump, per

V, B, Y, r = (slider(i)["value"] for i in ("zV", "zB", "zY", "zR")); Y = int(Y); r /= 100
zE = slider("zE"); print(f"처음 값: 평가액 {won(V)}, 취득가 {won(B)}, {Y}년, 연 {r:.0%}")
print(f"면세 한도 슬라이더의 간격: {zE['step']:.0f}달러")
for k, name in (("dom", "국내 소액주주"), ("kr", "해외주식"), ("us", "미국 거주")):
    m = re.search(rf"{k}: \{{ n: .*?26: \{{ zT: (\d+), zE: (\d+) \}}", p); T, E0 = int(m[1]), int(m[2]); E = snap(E0, zE)
    lump, per = tax(V, B, T / 100, Y, r, E)
    print(f"  {name} 세율 {T}% · 칩 {E0}달러 → 칸 {E:.0f}달러({won(E)})")
    print(f"    한 번에 {won(lump)} · 나눠 {won(sum(per))} · 해마다 {[int(x * FX / 1e4 + 0.5) for x in per]}")

print(f"\n250만 원 = {250e4 / FX:,.0f}달러\n  한 번에 옮길 때 세금: 250만 원이면 {won(tax(V, B, .22, Y, r, 250e4 / FX)[0])}, 칸 값 270만 원이면 {won(tax(V, B, .22, Y, r, 2000)[0])}")
print("\n나눠 옮긴 세금을 오늘 돈으로 할인하면(해외주식 22%)")
lump, per = tax(V, B, .22, Y, r, 2000)
for d in (0, .03, .06, .08, .10):
    pv = sum(x / (1 + d) ** y for y, x in enumerate(per)); print(f"  할인율 {d:4.0%}: {won(pv)}  한 번에보다 {won(pv - lump) if pv >= lump else '-' + won(lump - pv)}")
print("\n연 수익률이 0% 이면 한도를 여러 번 쓰는 효과만 남는다")
for y in (2, 4, 10):
    l, q = tax(V, B, .22, y, 0, 2000); print(f"  {y:>2}년: {won(sum(q))}  (한 번에보다 {won(l - sum(q))} 적다)")

def end_wealth(split):  # 옮긴 돈도 연 r 로 자라고 4년차에 모두 판다고 두고 세후 금액을 맞댄다
    n = Y if split else 1; rem, remB, new, basis = V, B, 0.0, 0.0
    for y in range(Y):
        if y < n:
            f = 1 / (n - y); sell = rem * f; g = max(0, sell - remB * f); x = max(0, g - 2000) * .22
            new += sell - x; basis += sell - x; remB *= 1 - f; rem -= sell
        if y < Y - 1: rem *= 1 + r; new *= 1 + r
    left = 0 if split else 2000  # 나눠 옮긴 쪽은 4년차 한도를 이미 썼다
    return new - max(0, new - basis - left) * .22
a, b = end_wealth(False), end_wealth(True)
print(f"\n4년차에 모두 팔았을 때 손에 남는 돈\n  한 번에 {won(a)} · 나눠 {won(b)} · 차이 {won(b - a)}")
