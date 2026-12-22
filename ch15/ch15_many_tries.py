# 15장: 기준을 여러 번 바꿔 볼수록 '가장 좋은 것'은 저절로 좋아진다. 실제 무작위 100회와 업종 11개 결과로 그 크기를 잰다.
import os, sys, re, json, math, random
from pathlib import Path
import numpy as np

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
def load(f, v): return json.loads(re.search(rf"const {v}=(\{{.*\}});", (ROOT / f).read_text(encoding="utf-8"), re.S).group(1).replace("NaN", "null"))
Q, P = load("src_kr/data4.js", "Q"), load("src_kr/data2.js", "P")
RF = next(x for x in P["etf5y"] if x["sym"] == "KODEX 200")["rf"]
PX, SPY, SEC = np.array(Q["px"]), np.array(Q["spy"]), np.array(Q["sector"]); T = len(Q["dates"]); G = PX[:, 1:] / PX[:, :-1] - 1
sharpe = lambda r: (r.mean() * 52 - RF) / (r.std() * math.sqrt(52))

def bt(idx, n, seed=None):  # ch15_bt_rebuild 의 bt 를 줄인 것(샤프만, 비용은 샤프에 안 들어간다)
    w = np.zeros(len(SEC)); R = []
    for t in range(52, T - 1):
        if (t - 52) % 13 == 0:
            if seed is None: v = {i: PX[i, t] / PX[i, t - 26] for i in idx}
            else: v = {i: (math.sin(seed * 12.9898 + i * 78.233 + t * 37.719) * 43758.5453) % 1 for i in idx}
            pick = sorted(idx, key=lambda i: -v[i])[:n]; w = np.zeros(len(SEC)); w[pick] = 1 / len(pick)
        r = w @ G[:, t]; R.append(r); w = w * (1 + G[:, t]) / (1 + r)
    return sharpe(np.array(R))

base = sharpe(SPY[53:] / SPY[52:-1] - 1); allidx = list(range(len(SEC)))
print(f"KODEX 200 샤프 {base:.2f} (첫 52주 뒤)\n\n업종 11개, 같은 규칙(6개월 모멘텀 상위 10, 분기)")
print("업종         종목 수  담긴 수  규칙 샤프  전부 담은 샤프")
beat = 0
for s in dict.fromkeys(Q["sector"]):
    idx = [i for i in allidx if SEC[i] == s]; a, b = bt(idx, 10), bt(idx, 999); beat += a > base
    print(f"{s:8} {len(idx):>6} {min(10, len(idx)):>8} {a:>10.2f} {b:>12.2f}")
print(f"KODEX 200보다 높은 업종 {beat}개 / 11개")

it = [i for i in allidx if SEC[i] == "정보기술"]
for name, idx in (("정보기술 18개", it), ("전체 188개", allidx)):
    s = np.array([bt(idx, 10, k) for k in range(1, 101)]); rng = random.Random(0)
    best = {k: np.mean([max(rng.sample(list(s), k)) for _ in range(4000)]) for k in (1, 5, 11, 20, 50)}
    print(f"\n{name}에서 무작위 10개 × 100회\n  평균 {s.mean():.2f}, 최고 {s.max():.2f}, KODEX 200보다 높은 회수 {(s > base).sum()}")
    print("  k번 해 보고 가장 좋은 것만 남긴 평균 샤프\n   ", "  ".join(f"k={k} {v:.2f}" for k, v in best.items()))
print("\nk번 가운데 하나라도 상위 5%에 들 확률 1-0.95^k\n ", "  ".join(f"k={k} {1 - .95 ** k:.0%}" for k in (1, 5, 11, 20, 50)))
