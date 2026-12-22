# 13장: 같은 '최소 금액'이 화면 코드 네 곳에 따로 적혀 있다. 네 사본을 읽어 서로 맞는지 대조한다.
import os, sys, re, ast
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
html = (ROOT / "src/index.html").read_text(encoding="utf-8")
s1 = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
s4 = (ROOT / "assets/kr_screens4.js").read_text(encoding="utf-8")
FX = 1350  # build_data_kr.py:40 과 build_site.py:39 에 적힌 환율 상수

def won(v):  # 화면의 krwFmt 와 같은 모양
    return f"{v / 1e8:.2f}".rstrip("0").rstrip(".") + "억 원" if v >= 1e8 else f"{round(v / 1e4):,}만 원"
def dollars(text):  # 글자 속 $숫자 모두
    return [int(x.replace(",", "")) for x in re.findall(r"\$(\d[\d,]*)", text)]

# JS 배열은 따옴표·숫자뿐이라 파이썬 리터럴로 그대로 읽힌다
PROV = ast.literal_eval(re.search(r"const PROV=(\[\[.*?\]\]);", html).group(1))
BARS = ast.literal_eval(re.search(r"EXTRA\[7\]=function\(\)\{const M=(\[\[.*?\]\]);", s4).group(1))
MINS = dict(re.findall(r"'([^']+)':(\d+)", re.search(r"const mins=\{(.*?)\};", s1).group(1)))
SIZE = ast.literal_eval(re.search(r"'공개 최소 금액\(2차\)'\],(\[\[.*?\]\])\)", s1).group(1))

print(f"A 사실표 PROV       {len(PROV)}줄  상태 칸:", {k: sum(r[4] == k for r in PROV) for k in sorted({r[4] for r in PROV})})
print(f"B 막대 배열 M       {len(BARS)}개  (천 달러 단위)")
print(f"C 거르기 사전 mins  {len(MINS)}개  (달러 단위)")
print(f"D 계좌 크기별 표    {len(SIZE)}줄  (마지막 줄은 지수 ETF)")

KEY = ["Fidelity", "Public", "Frec", "Schwab", "Vanguard", "Wealthfront", "KB증권", "NH투자증권"]
print("\n제공사별 최소 금액(천 달러). - = 그 사본에 줄이 없다")
print("                 A       B       C       D")
for k in KEY:
    a = sorted({d for r in PROV if r[0].startswith(k) for d in dollars(r[1])})
    b = sorted(int(m[1] * 1000) for m in BARS if m[0].startswith(k))
    c = sorted(int(v) for n, v in MINS.items() if n.startswith(k))
    d = sorted({x for r in SIZE if r[0].startswith(k) for x in dollars(r[1])})
    raw = [r[1] for r in PROV if r[0].startswith(k)][0]
    cell = lambda v, own: "/".join(f"{x // 1000}" for x in v) if v else ("KRW" if own else "-")
    row = [cell(a, "만 원" in raw), cell(b, 0), cell(c, 0), cell(d, any(r[0].startswith(k) for r in SIZE))]
    print(k + " " * (11 - len(k.encode("cp949"))) + "".join(f"{x:>8}" for x in row))

lo, hi = min(m[1] for m in BARS) * 1000 * FX, max(m[1] for m in BARS) * 1000 * FX
print(f"\n막대 배열의 범위: {won(lo)} ~ {won(hi)}")
print("계좌 크기로 거르기(C 사본 기준)")
for acct in (5000, 20000, 100000, 250000, 300000):
    ok = [n for n, v in MINS.items() if int(v) <= acct]
    print(f"  {won(acct * FX):>9}: {len(ok)}개", "· Vanguard 는 사전에 없어 빠진다" if acct >= 250000 else "")
n_fx = {f: (ROOT / f).read_text(encoding="utf-8").replace("1,350", "1350").count("1350")
        for f in ("build_site.py", "update/pipeline_kr/build_data_kr.py", "assets/kr_panels.js", "assets/i18n_kr.js", "assets/kr_screens.js", "src/index.html")}
print("환율 상수 1350 이 적힌 곳:")
for f, n in n_fx.items():
    if n: print(f"  {f}: {n}번")
