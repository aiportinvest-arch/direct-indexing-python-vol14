# 6장: 봉인 해시를 같은 순서 규칙으로 다시 만들고, 무엇이 해시 안에 있고 무엇이 밖에 있는지 확인한다.
import os, sys, ast, json, copy, hashlib
from collections import Counter
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch06/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); K = ROOT / "update" / "pipeline_kr"
SEL = json.load(open(K / "cache_kr" / "etf_selection.json", encoding="utf-8"))
F = ("base", "rule", "min_cap_eok", "latest_start", "criteria", "chosen")

def seal(o):
    body = json.dumps({k: o[k] for k in F}, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(body.encode("utf-8")).hexdigest()
def changed(edit):
    o = copy.deepcopy(SEL); edit(o); return seal(o)

print("기록된 해시 ", SEL["sha256"][:32], "…")
print("다시 만든 값", seal(SEL)[:32], "…", "일치" if seal(SEL) == SEL["sha256"] else "불일치")

print("\n[하나만 바꾸면]")
def cap(o): o["chosen"][0]["cap"] += 1
def dot(o): o["rule"] += "."
print("  순자산 하한 100 → 500       ", changed(lambda o: o.update(min_cap_eok=500))[:16])
print("  규칙 문장 끝에 마침표 하나   ", changed(dot)[:16])
print("  첫 ETF 시가총액 +1억 원      ", changed(cap)[:16])
print("  봉인 시각을 다른 날로        ", changed(lambda o: o.update(sealed_at="2030-01-01"))[:16], "(그대로)")
print("  살펴본 후보 목록을 비움      ", changed(lambda o: o.update(considered=[]))[:16], "(그대로)")

# 규칙 문장은 소스 파일 머리 설명 그대로인가, 그 문장과 결과는 맞는가
src = (K / "select_etfs_kr.py").read_text(encoding="utf-8"); tree = ast.parse(src)
print("\n[규칙 문장] 소스 머리 설명과 같은가:", ast.get_docstring(tree, clean=False).strip() == SEL["rule"])
print("  문장:", SEL["rule"].split("\n")[2].split(", 유형은")[0])
TYPES = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and n.targets[0].id == "TYPES")
got = Counter(x["type"] for x in SEL["chosen"])
print(f"  코드의 유형 표: {len(TYPES)}개 유형, 최대 개수가 2인 유형:", ", ".join(x[0] for x in TYPES if x[3] == 2))
print("  실제로 2개 뽑힌 유형:", ", ".join(k for k, v in got.items() if v == 2))
print("  하나도 못 뽑힌 유형:", ", ".join(x[0] for x in TYPES if x[0] not in got))
bad = [x for x in SEL["considered"] if not x["ok"]]
print(f"  살펴본 후보 {len(SEL['considered'])}개 가운데 이력 부족 {len(bad)}개, 뽑힌 것 {len(SEL['chosen'])}개")

# 화면으로 넘어간 봉인 사본만으로 해시를 다시 만들 수 있는가
t = (ROOT / "src_kr" / "seal.js").read_text(encoding="utf-8")
web = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
print("\n[화면 사본] 해시 재료 가운데 빠진 칸:", [k for k in F if k not in web] or "없음")
print("  봉인 시각:", web["sealed_at"], " 판정 기준:", web["criteria"])
b = (K / "build_data_kr.py").read_text(encoding="utf-8").splitlines()[76]
print("  판정 줄이 봉인 파일의 criteria 를 읽는가:", "criteria" in b, "(0.10·0.60·0.40 을 직접 적음)")
