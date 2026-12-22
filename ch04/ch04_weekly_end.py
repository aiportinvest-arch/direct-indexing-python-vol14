# 4장: 누적 성과 화면의 끝 값, 날짜 두 개, 1·3년 표를 저장된 주간 계열로 다시 구한다.
import os, sys, re, json, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch04/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
S = P["series"]; k = S["KODEX 200"]; n = len(k["g"])

# 1) 마지막 점의 이름표와 실제 가격 날짜
px = json.load(open(ROOT / "update/pipeline_kr/cache_kr/etf_prices.json", encoding="utf-8"))["069500"]["px"]
print(f"주간 점 {n}개, 이름표 {k['d'][0]} ~ {k['d'][-1]}")
print(f"가격 원자료의 마지막 날짜 {max(px)}, 화면 기준일 {P['asof']}")

# 2) 끝 값이 화면 글자가 되기까지: toFixed(2) → '$2.11' → (2.11 × 1000)원
def won(g):
    a, b = re.fullmatch(r"\$(\d+)\.(\d\d)", f"${g:.2f}").groups()
    return round(float(a + "." + b) * 1000)
print("\n[끝 값] 저장값 → 화면 글자 (반올림 전)")
for s in ("KODEX 200", "KODEX Top10동일가중", "TIGER 로우볼", "KODEX 우량주", "KODEX 가치주", "TIME 코스피액티브"):
    g = S[s]["g"][-1]; print(f"  {g:.4f} → {won(g):,}원 ({g*1000:,.1f}원)  {s}")

# 3) 날짜가 둘인 이유: 옛 재생 막대는 max=260 으로 고정
src = (ROOT / "assets" / "kr_screens4.js").read_text(encoding="utf-8")
mx = int(re.search(r'id="gSc" min="2" max="(\d+)"', src).group(1))
print(f"\n[날짜] 옛 막대 max={mx} → d[{mx-1}] = {k['d'][mx-1]} (값 {k['g'][mx-1]})")
print(f"       새 재생기 마지막 d[{n-1}] = {k['d'][n-1]} (값 {k['g'][n-1]})")

# 4) 1·3년 표(주간 계산): 샤프의 분자가 5년 표와 다르다
def sd(r):
    m = sum(r) / len(r); return math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1))
def calc(sym, Y):
    rf = next(x["rf"] for x in P["etf5y"] if x["sym"] == sym)
    g = S[sym]["g"]; m = min(len(g) - 1, round(52 * Y)); a = g[len(g) - 1 - m:]
    r = [a[i + 1] / a[i] - 1 for i in range(len(a) - 1)]
    cagr = (a[-1] / a[0]) ** (52 / len(r)) - 1; vol = sd(r) * math.sqrt(52)
    pk, mdd = a[0], 0.0
    for v in a: pk = max(pk, v); mdd = min(mdd, v / pk - 1)
    return cagr, vol, (cagr - rf) / vol, (sum(r) / len(r) * 52 - rf) / vol, mdd
print("\n[기간별] 연수익 / 변동성 / 화면 샤프 / 산술평균 샤프 / 낙폭")
for s in ("KODEX 200", "TIGER 로우볼", "PLUS 고배당주"):
    for Y in (1, 3, 5):
        c, v, sh, sh2, md = calc(s, Y)
        print(f"  {Y}년 {c*100:5.1f}% / {v*100:4.1f}% / {sh:5.2f} / {sh2:5.2f} / {md*100:.1f}%  {s}")
    x = next(y for y in P["etf5y"] if y["sym"] == s)
    print(f"  5년 표(일간)  샤프 {x['sharpe']:.2f}, 낙폭 {x['mdd']*100:.1f}%")
