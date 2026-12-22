# 8장: '큰 업종'을 정하는 키워드 규칙을 구성 종목에 다시 돌린다.
# 수집기는 실행하지 않고 BIG 표와 big() 두 조각만 꺼낸다.
import ast, json, os, sys
from collections import defaultdict
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면",
          "ch08/out/ 의 출력 파일을 읽으면 된다.")
    sys.exit(2)
PIPE = Path(os.environ["AIPORT_ROOT"]) / "update" / "pipeline_kr"
body = []
code = (PIPE / "collect_kospi200.py").read_text(encoding="utf8")
for node in ast.parse(code).body:
    names = {t.id for t in getattr(node, "targets", [])
             if isinstance(t, ast.Name)}
    if "BIG" in names or getattr(node, "name", "") == "big":
        body.append(node)
ns, mod = {}, ast.Module(body=body, type_ignores=[])
exec(compile(mod, "rule", "exec"), ns)
BIG, big = ns["BIG"], ns["big"]
text = (PIPE / "cache_kr" / "constituents.json")
cons = json.loads(text.read_text(encoding="utf8"))["cons"]

diff = [c["name"] for c in cons if big(c["ind"]) != c["sector"]]
groups = defaultdict(list)
for c in cons: groups[c["ind"]].append(c)
print(f"종목 {len(cons)}개, 세부 업종 {len(groups)}개,",
      f"저장된 업종과 다른 종목 {len(diff)}개")

def hits(ind):            # 키워드가 걸리는 큰 업종 모두(앞 순서대로)
    return [(b, k) for b, ks in BIG for k in ks if k in ind]

print("\n둘 이상의 큰 업종에 걸린 세부 업종 (맨 앞이 채택)")
weight = lambda g: sum(c["w"] for c in g) * 100
for ind, g in sorted(groups.items(), key=lambda x: -weight(x[1])):
    h = hits(ind)
    if len({b for b, _ in h}) > 1:
        chain = " > ".join(f"{b}({k})" for b, k in h)
        print(f"  {ind} {weight(g):.2f}%: {chain}")

print("\n아무 키워드에도 안 걸려 '기타'가 된 종목")
for ind, g in groups.items():
    if not hits(ind):
        who = ", ".join(c["name"] for c in g)
        print(f"  {ind}: {who} ({weight(g):.2f}%)")

print("\n이름만 보면 헷갈리는 자리")
for n in ("한국전력", "한국가스공사", "지역난방공사", "NAVER",
          "카카오", "LG에너지솔루션", "SK스퀘어"):
    c = next(c for c in cons if c["name"] == n)
    print(f"  {n}: {c['ind']} → {c['sector']} ({c['w'] * 100:.2f}%)")

def share(rule):
    s = defaultdict(float)
    for c in cons: s[rule(c)] += c["w"] * 100
    return s

def alt(c):               # 규칙 밖에서 네 줄만 손으로 옮긴다
    if "유틸리티" in c["ind"]: return "유틸리티"
    if c["ind"] == "전기장비": return "산업재"
    if c["ind"] == "양방향미디어와서비스": return "통신서비스"
    if c["ind"] == "건강관리장비와용품": return "헬스케어"
    return c["sector"]

a, b = share(lambda c: c["sector"]), share(alt)
print("\n네 줄을 옮겼을 때 업종 비중%  규칙대로  옮긴 뒤")
for k in sorted(a, key=lambda k: -a[k]):
    if abs(a[k] - b[k]) > 0.005:
        print(f"  {k + '　' * (6 - len(k))}{a[k]:>22.2f} {b[k]:>8.2f}")
