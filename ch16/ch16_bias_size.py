# 16장: 선행 편향의 크기를 실제 자료로 잰다. 오늘의 비중·오늘의 구성을 5년 전에 들고 갔다면 얼마나 좋아 보이나.
import os, sys, re, json, math
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch16/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, D = load("src_kr/data4.js", "Q"), load("src_kr/data.js", "D")
PX, W, S = np.array(Q["px"]), np.array(Q["w"]), np.array(Q["spy"]); T = PX.shape[1]; G = PX[:, 1:] / PX[:, :-1]; yrs = (T - 1) / 52

def run(w, every=13):  # 목표 비중으로 분기마다 되돌린다, 비용 0
    w0 = w / w.sum(); w = w0.copy(); eq = 1.0
    for t in range(T - 1):
        if t % every == 0: w = w0.copy()
        r = w @ G[:, t]; eq *= r; w = w * G[:, t] / r
    return eq ** (1 / yrs) - 1
bm = S[-1] ** (1 / yrs) - 1; order = np.argsort(-W)
print(f"{Q['dates'][0]} ~ {Q['dates'][-1]}, 종목 {Q['n']}개, KODEX 200 연 {bm:.1%}")
print("\n연 수익률  대비    들고 간 방법")
for name, w in (("오늘 비중 그대로 188종목", W), ("오늘 비중 상위 10종목", np.where(np.isin(np.arange(len(W)), order[:10]), W, 0)),
                ("188종목 동일 비중", np.ones(len(W))), ("오늘 상위 10종목 동일 비중", np.isin(np.arange(len(W)), order[:10]) * 1.0)):
    c = run(w); print(f"  {c:>6.1%} {(c - bm) * 100:>+8.1f}%p   {name}")

g = PX[:, -1]  # 5년 총수익 배수
print("\n오늘 비중이 큰 순으로 다섯 묶음을 만들면(KODEX 200 은 " + f"{S[-1]:.2f}배)\n  묶음    비중 합  중앙값   KODEX 보다 오른 종목")
for k, b in enumerate(np.array_split(order, 5), 1):
    print(f"  {k}  {len(b)}종목  {W[b].sum() / W.sum():>6.1%}   {np.median(g[b]):.2f}배   {(g[b] > S[-1]).mean():>4.0%}")
back = W / g; back /= back.sum()  # 주식 수가 그대로였다고 가정하고 5년 전 비중을 되돌려 본다
print("\n5년 전 비중을 거꾸로 추정하면(주식 수 고정 가정)")
for i in order[:4]: print(f"  {Q['tick'][i]}: 오늘 {W[i] / W.sum():.1%} ← 5년 전 {back[i]:.1%} (5년 {g[i]:.1f}배)")
print(f"  이 추정 비중으로 사서 그대로 둔 경우 연 {((back @ g) ** (1 / yrs) - 1):.1%} (KODEX 200 대비 {((back @ g) ** (1 / yrs) - 1 - bm) * 100:+.1f}%p)")

print("\n화면 01 이 저장한 2년 초과수익(해석 금지 표시가 붙은 값)")
print("  " + "  ".join(f"N={b['N']} {b['excess_ann_pct']:+.1f}%p" for b in D["by_N"] if b["N"] in (10, 50, 100, D["n_received"])))
