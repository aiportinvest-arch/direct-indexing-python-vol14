# 13장: 공개 연구 표의 방향 칩은 '앞 글자 맞추기'로 거른다. 어떤 줄이 어느 칩에 걸리는지, 출처 줄과 표가 맞는지 센다.
import os, sys, re, ast
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch13/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
s = (ROOT / "assets/kr_screens.js").read_text(encoding="utf-8")
EV = ast.literal_eval(re.search(r"const EV=(\[\[.*?\]\]);", s).group(1))
short = lambda t: re.split(r"[(·“ ]", t)[0]

def screen(f):  # kr_screens.js:111 의 거르개
    return [e for e in EV if not f or e[2].startswith(f)]
def exact(f):  # 괄호 앞 낱말이 칩과 같을 때만
    return [e for e in EV if not f or e[2].split("(")[0].strip() == f]

print(f"연구 표 {len(EV)}줄")
for chip in ("", "우위", "조건부", "열위"):
    a, b = screen(chip), exact(chip)
    print(f"  칩 {chip or '전체':4} 화면 {len(a)}줄  정확히 맞추면 {len(b)}줄")
    if chip and len(a) != len(b):
        print("     잘못 걸린 줄:", [(e[0], e[2]) for e in a if e not in b])

blk = s[s.index("def(21,"):s.index("/* ---- 22 ")]
names = re.search(r"\$\{src\('([^']*?) 공개 자료", blk).group(1).split("·")
table = [short(e[0]) for e in EV]
print("\n출처 줄 이름:", names)
print("표 첫 낱말  :", table)
print("출처에만 있는 이름:", [n for n in names if not any(n in e[0] for e in EV)])
print("표에만 있는 자료  :", [t for t, e in zip(table, EV) if not any(n in e[0] for n in names)])

kinds = {}
for e in EV:
    k = "사업자" if "사업자" in e[3] else "대학 연구소" if "대학" in e[3] else "교육 자료" if "교육" in e[3] else "이 사이트" if "우리" in e[0] else "비고에 성격 없음"
    kinds.setdefault(k, []).append(short(e[0]))
print("\n비고로 본 자료의 성격")
for k, v in kinds.items(): print(f"  {k}: {len(v)}줄 {v}")
