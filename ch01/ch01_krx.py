# 1장: 미국 판 화면 코드를 한국 판으로 바꾸는 krx() 를 build_site.py 에서 꺼내 그대로 돌린다.
# (1) 기호표 SYMMAP 이 몇 개를 몇 개로 바꾸는지, (2) src/screens*.js 에 krx 를 적용한 결과가
# assets/kr_screens*.js 와 글자 하나까지 같은지, (3) 금액 표시 함수가 어떻게 바뀌는지 본다.
import os, sys, ast, re, warnings
from pathlib import Path
warnings.filterwarnings("ignore", category=SyntaxWarning)   # build_site.py 33줄의 '\d' 경고는 결과와 무관
from collections import defaultdict

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch01/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])

# 1) build_site.py 에서 SYMMAP 과 krx 만 꺼낸다(빌드 전체는 돌리지 않음: site/·dist/ 를 지우고 쓰기 때문)
src = (ROOT / "build_site.py").read_text(encoding="utf-8")
body = []
for node in ast.parse(src).body:
    names = {t.id for t in getattr(node, "targets", []) if isinstance(t, ast.Name)}
    if isinstance(node, ast.FunctionDef): names.add(node.name)
    if names & {"SYMMAP", "krx"}: body.append(node)
ns = {"re": re}
exec(compile(ast.Module(body=body, type_ignores=[]), "build_site.py", "exec"), ns)
SYMMAP, krx = ns["SYMMAP"], ns["krx"]

# 2) 기호표: 미국 기호 17개 → 국내 ETF 이름 몇 개?
inv = defaultdict(list)
for k, v in SYMMAP.items(): inv[v].append(k)
print(f"SYMMAP 미국 기호 {len(SYMMAP)}개 → 국내 이름 {len(inv)}개")
for v, ks in inv.items():
    if len(ks) > 1: print(f"  둘이 하나로: {' + '.join(ks)} → {v}")

# 3) 화면 코드 다섯 파일: krx(src) == assets/kr_* ?
for i in ["", "2", "3", "4", "5"]:
    a = (ROOT / "src" / f"screens{i}.js").read_text(encoding="utf-8")
    b = (ROOT / "assets" / f"kr_screens{i}.js").read_text(encoding="utf-8")
    k = krx(a)
    nd = sum(1 for x, y in zip(a.splitlines(), b.splitlines()) if x != y)
    print(f"screens{i}.js  원본 {len(a):>6}자 → 변환 {len(k):>6}자  kr_screens{i}.js 와 같음={k == b}  바뀐 줄 {nd}")
    for n, (x, y) in enumerate(zip(k.splitlines(), b.splitlines()), 1):
        if x != y:
            j = next((j for j, (p, q) in enumerate(zip(x, y)) if p != q), min(len(x), len(y)))
            print(f"    {n}줄만 다름: 변환 …{x[j - 12:j + 10]}…  사본 …{y[j - 12:j + 11]}…")

# 4) 금액 표시 함수: index.html 132줄의 usd 를 krx 에 넣으면
line = (ROOT / "src" / "index.html").read_text(encoding="utf-8").splitlines()[131]
usd_us = re.search(r"usd=x=>.*?;", line).group(0)
usd_kr = krx(usd_us)
print("원본:", usd_us)
print("변환:", usd_kr)

# 5) 칸 이름 '계좌 크기($)': kr_screens5.js 에는 ($) 그대로, i18n_kr.js 규칙이 화면에서 (원)으로 바꾼다
s5 = (ROOT / "assets" / "kr_screens5.js").read_text(encoding="utf-8")
print("kr_screens5.js 의 칸 이름:", re.search(r"<label>(계좌 크기\(\$\))</label>", s5).group(1))
rule = (ROOT / "assets" / "i18n_kr.js").read_text(encoding="utf-8")
print("i18n_kr.js 규칙 있음:", r"[/\(\$\)/g, '(원)']" in rule, "→ 화면:", re.sub(r"\(\$\)", "(원)", "계좌 크기($)"))
