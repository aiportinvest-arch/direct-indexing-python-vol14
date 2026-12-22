# 3장: 비교 ETF 16종이 정말 '규칙'에서 나왔는지, 저장된 후보 기록(etf_selection.json)으로 다시 고른다.
# 규칙표 TYPES 는 select_etfs_kr.py 에서 ast 로 꺼낸다(수집은 돌리지 않음). 봉인 해시도 다시 계산한다.
import os, sys, ast, re, json, hashlib
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
P = Path(os.environ["AIPORT_ROOT"]) / "update" / "pipeline_kr"
tree = ast.parse((P / "select_etfs_kr.py").read_text(encoding="utf-8"))
want = {"MINCAP", "LATEST_START", "TYPES"}
cfg = {n.targets[0].id: ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") in want}
S = json.loads((P / "cache_kr" / "etf_selection.json").read_text(encoding="utf-8"))

def pick(rows, mincap):  # 순자산 순으로 훑어 이력이 충분한 것만 최대 k개
    chosen = []
    for name, inc, exc, k, _ in cfg["TYPES"]:
        c = [x for x in rows if x["type"] == name and x["cap"] >= mincap]
        assert all(re.search(inc, x["name"]) and not (exc and re.search(exc, x["name"])) for x in c), name
        ok = [x for x in sorted(c, key=lambda x: -x["cap"]) if x["start"] <= cfg["LATEST_START"]]
        chosen += [(name, x["name"]) for x in ok[:k]]
    return chosen

log = S["considered"]; got = pick(log, cfg["MINCAP"]); saved = [(x["type"], x["name"]) for x in S["chosen"]]
print(f"후보 기록 {len(log)}줄 → 규칙으로 다시 고른 {len(got)}종, 저장된 목록과 {'같음' if got == saved else '다름'}")
print(f"\n{'유형':<16}{'최대':>3}{'훑음':>4}{'이력 부족':>5}{'뽑힘':>4}")
for name, _, _, k, _ in cfg["TYPES"]:
    c = [x for x in log if x["type"] == name]
    print(f"{name:<16}{k:>4}{len(c):>5}{sum(not x['ok'] for x in c):>7}{sum(t == name for t, _ in got):>6}")

for cap in (100, 200, 500):
    g = pick(log, cap); print(f"순자산 하한 {cap}억 원: {len(g)}종, 빈 유형 {len(cfg['TYPES']) - len({t for t, _ in g})}개")
print("  (500억 원으로 올릴 때 빠지는 것:", ", ".join(n for t, n in got if (t, n) not in pick(log, 500)) + ")")

body = json.dumps({k: S[k] for k in ("base", "rule", "min_cap_eok", "latest_start", "criteria", "chosen")}, ensure_ascii=False, sort_keys=True)
h = hashlib.sha256(body.encode("utf-8")).hexdigest()
print(f"\n봉인 해시 다시 계산 {h[:16]}…  저장 {S['sha256'][:16]}…  {'같음' if h == S['sha256'] else '다름'}")
print("해시에 든 규칙 문장:", re.search(r"유형별[^,]*", S["rule"]).group(0))
print("해시에 키워드 규칙표가 들어 있나:", "저변동|로우볼" in body)
print("최대 2개인 유형:", ", ".join(t[0] for t in cfg["TYPES"] if t[3] == 2))
print("파일에 적힌 봉인 시각:", S["sealed_at"])
