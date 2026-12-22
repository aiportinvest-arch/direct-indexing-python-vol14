# 13장: 막대 화면의 '내 계좌 1만 원.0K' 는 왜 생기나. 달러→원 치환 규칙을 파이썬으로 옮겨 재현한다.
import os, sys, re, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

def js_round(x): return int(x + 0.5)  # JS Math.round (양수)
def fmt(v):  # i18n_kr.js:9
    return re.sub(r"\.?0+$", "", f"{v / 1e8:.2f}") + "억 원" if v >= 1e8 else f"{js_round(v / 1e4):,}만 원"
num = lambda s: float(s.replace(",", ""))
RULES = [  # i18n_kr.js:11-14 의 달러 규칙(순서대로)
    (r"\(\$\)", lambda m: "(원)"),
    (r"\$(\d+)\.(\d\d)(?!\d)", lambda m: f"{js_round(float(m[1] + '.' + m[2]) * 1000):,}원"),
    (r"\$(\d[\d,]*)k(?![A-Za-z])", lambda m: fmt(num(m[1]) * 1000 * 1350)),
    (r"\$(\d[\d,]*)(?![\d,])", lambda m: fmt(num(m[1]) * 1350)),
]
def tr(s, rules=RULES):
    for rx, f in rules: s = re.sub(rx, f, s)
    return s
cat = json.loads(re.search(r"DI_CAT=(\{.*\});", (ROOT / "assets/i18n_ko.js").read_text(encoding="utf-8")).group(1))
src = (ROOT / "assets/i18n_kr.js").read_text(encoding="utf-8")
print("문구 사전", len(cat), "줄 · 'K' 가 든 최소 금액 이름표:", sum(bool(re.search(r"\$\d+K", k)) for k in cat), "줄")
print("소문자 k 규칙이 원본에 있나:", "k(?![A-Za-z])/g" in src, "· 대문자 K 규칙:", "K(?![A-Za-z])/g" in src)

# 막대 그림이 만드는 이름표: 눈금은 '$'+v.toFixed(0)+'K', 선 이름은 '내 계좌 $'+a.toFixed(1)+'K'
print("\n원래 글자 → 치환 뒤(지금 화면)")
for s, usd in [("$0K", 0), ("$250K", 250e3), ("내 계좌 $5.0K", 5e3), ("내 계좌 $20.0K", 20e3), ("내 계좌 $100.0K", 100e3), ("$1,000", 1e3), ("$100,000", 1e5)]:
    print(f"{s} → {tr(s)}  (뜻: {fmt(usd * 1350)})")

# 고친 규칙: 소수와 대·소문자를 함께 받고, 두 자리 소수(성장 배수) 규칙보다 먼저 본다
FIX = [RULES[0], (r"\$(\d[\d,]*(?:\.\d+)?)[kK](?![A-Za-z])", lambda m: fmt(num(m[1]) * 1000 * 1350))] + RULES[1:2] + RULES[3:]
print("\n고친 규칙")
for s in ("$0K", "$250K", "내 계좌 $5.0K", "내 계좌 $20.0K", "$1.85", "$1,000"):
    print(f"{s} → {tr(s, FIX)}")
