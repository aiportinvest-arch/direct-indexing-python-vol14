# 8장: 업종 제외 비용을 저장된 가격에서 다시 구하고,
# 화면의 근사식(제곱합 제곱근)을 26가지 조합의 실제 값과 견준다.
import json, os, sys
from itertools import combinations
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면",
          "ch08/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
import numpy as np, pandas as pd
ROOT = Path(os.environ["AIPORT_ROOT"])
CACHE = ROOT / "update" / "pipeline_kr" / "cache_kr"

def load(name):
    p = CACHE / name
    return json.loads(p.read_text(encoding="utf8"))

def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index)
    return s.sort_index().astype(float)

cons = load("constituents.json")["cons"]
px = load("prices.json")["px"]
bench = ser(load("etf_prices.json")["069500"]["px"])
stk = pd.DataFrame({c["code"]: ser(px[c["code"]])
                    for c in cons})
start = bench.index[-1] - pd.Timedelta(days=730)
two = stk.loc[stk.index >= start]
two = two.dropna(axis=1, thresh=int(len(two) * 0.95))
two = two.ffill().dropna(axis=1)
rt = two.pct_change().iloc[1:]
bm = bench.reindex(two.index).ffill().pct_change().iloc[1:]
w = pd.Series({c["code"]: c["w"] for c in cons})[list(two)]
w = w / w.sum()
sec = pd.Series({c["code"]: c["sector"] for c in cons})[list(two)]

def te(drop):            # 업종들을 빼고 남은 비중을 합 1 로
    k = w[~sec.isin(drop)]; k = k / k.sum()
    d = (rt[k.index] * k).sum(axis=1) - bm
    return float(d.std() * np.sqrt(252)) * 100

text = (ROOT / "src_kr" / "data.js").read_text(encoding="utf8")
text = text[text.index("=") + 1:].rstrip().rstrip(";")
D = json.loads(text)
saved = {e["excluded"]: e for e in D["exclude"]}
floor, top5 = te([]), list(saved)
share = w.groupby(sec).sum().sort_values(ascending=False)

print(f"바닥값(아무것도 안 뺌) {floor:.3f}%")
print("단독 제외        비중%  다시계산   저장값  바닥 위%p")
one = {}
for s in share.index:
    one[s] = te([s]); v = saved.get(s)
    old = f"{v['te_ann_pct']:.3f}" if v else "-"
    print(f"  {s + '　' * (6 - len(s))}{share[s] * 100:>7.2f}",
          f"{one[s]:>8.3f} {old:>8} {one[s] - floor:>7.2f}")

rows = []
for k in range(2, 6):
    for c in combinations(top5, k):
        true = te(c)
        sq = sum(one[s] ** 2 for s in c)
        screen = np.sqrt(sq)                       # 화면 식
        once = np.sqrt(sq - (k - 1) * floor ** 2)  # 바닥을 한 번만
        gone = sum(share[s] for s in c) * 100
        rows.append((c, gone, true, screen, once))

SHORT = dict(zip(top5, ("정보", "산업", "금융", "경기", "헬스")))
def show(r):
    c, sh, t, s, o = r
    n = "·".join(SHORT[x] for x in c)
    n += " " * (18 - 2 * len(n) + n.count("·"))
    print(f"  {n}{sh:>6.1f} {t:>7.2f} {s:>8.2f} {o:>8.2f}")

two_ = [r for r in rows if len(r[0]) == 2]
print(f"\n조합 {len(rows)}가지 중 두 업종 {len(two_)}가지")
print("  조합             비중%    실제  화면근사  바닥한번")
for r in two_: show(r)
print("  셋 이상에서 실제 값이 가장 큰 셋")
big = [r for r in rows if len(r[0]) > 2]
for r in sorted(big, key=lambda r: -r[2])[:3]: show(r)

IT = [r for r in rows if "정보기술" in r[0]]
no = [r for r in rows if "정보기술" not in r[0]]
print("\n평균 절대 오차%p     화면근사  바닥한번")
for label, g in (("모든 조합    ", rows), ("정보기술 포함", IT),
                 ("정보기술 없음", no)):
    e = [np.mean([abs(r[j] - r[2]) for r in g]) for j in (3, 4)]
    print(f"  {label} {len(g)}가지 {e[0]:>6.2f} {e[1]:>8.2f}")
less = sum(r[3] < r[2] for r in rows)
print(f"화면 근사가 실제보다 작은 조합 {less}가지")

# 공분산 7×7(전체 묶음, 다섯 업종의 몫, 기준)이면 정확히 나온다
c_ = rt * w
part = pd.DataFrame({s: c_.loc[:, sec == s].sum(axis=1)
                     for s in top5})
X = pd.concat([c_.sum(axis=1), part, bm], axis=1)
S = np.cov(X.values.T) * 252
worst = 0
for r in rows:
    keep = 1 - r[1] / 100
    v = [-(s in r[0]) / keep for s in top5]
    v = np.array([1 / keep] + v + [-1.0])
    worst = max(worst, abs(np.sqrt(v @ S @ v) * 100 - r[2]))
print(f"공분산 {len(S)}×{len(S)}로 낸 26가지의 최대 오차 {worst:.0e}%p")
