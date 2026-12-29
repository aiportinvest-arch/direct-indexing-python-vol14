# Chapter 8: rerun the keyword rule that sets the 'big sector' on the constituents.
# The collector is not executed; only the BIG table and big() are taken out.
import ast, json, os, sys
from collections import defaultdict
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch08/out/.")
          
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
print(f"{len(cons)} stocks, {len(groups)} sub-industries,",
      f"{len(diff)} stocks differ from the stored sector")

def hits(ind):            # every big sector whose keyword matches (in order)
    return [(b, k) for b, ks in BIG for k in ks if k in ind]

EN = dict(zip(['정보기술', '산업재', '금융', '경기소비재', '헬스케어', '소재', '필수소비재', '에너지', '통신서비스', '기타', '유틸리티'],
         ['Info. Technology', 'Industrials', 'Financials', 'Cons. Discretion.', 'Health Care', 'Materials', 'Cons. Staples', 'Energy', 'Communication', 'Other', 'Utilities']))
EI = dict(zip(['전기장비', '자동차부품', '전기유틸리티', '무역회사와판매업체', '가스유틸리티', '가정용기기와용품', '상업서비스와공급품', '건강관리장비와용품', '핸드셋', '복합유틸리티', '양방향미디어와서비스', '전기제품', '반도체와반도체장비'],
         ['Electrical equipment', 'Auto parts', 'Electric utilities', 'Trading & distribution', 'Gas utilities', 'Household appliances', 'Commercial services', 'Health equipment', 'Handsets', 'Multi-utilities', 'Interactive media', 'Electrical products', 'Semiconductors']))
EW = dict(zip(['전기', '자동차', '유틸', '무역', '판매', '가스', '전기장비', '자동차부품'],
         ['electric', 'automobile', 'util', 'trading', 'sales', 'gas', 'Electrical equipment', 'Auto parts']))
CO = dict(zip(['코웨이', '에스원', '에스디바이오센서', '영풍', '한국전력', '한국가스공사', '지역난방공사', 'NAVER', '카카오', 'LG에너지솔루션', 'SK스퀘어'],
         ['Coway', 'S-1', 'SD Biosensor', 'Young Poong', 'KEPCO', 'KOGAS', 'Korea District Heating', 'NAVER', 'Kakao', 'LG Energy Solution', 'SK Square']))
print("\nsub-industries matching two or more big sectors (the first wins)")
weight = lambda g: sum(c["w"] for c in g) * 100
for ind, g in sorted(groups.items(), key=lambda x: -weight(x[1])):
    h = hits(ind)
    if len({b for b, _ in h}) > 1:
        chain = " > ".join(f"{EN[b]}({EW.get(k, k)})" for b, k in h)
        print(f"  {EI[ind]} {weight(g):.2f}%: {chain}")

print("\nstocks that match no keyword and become 'Other'")
for ind, g in groups.items():
    if not hits(ind):
        who = ", ".join(CO[c["name"]] for c in g)
        print(f"  {EI[ind]}: {who} ({weight(g):.2f}%)")

print("\nplaces where the names alone mislead")
for n in ("한국전력", "한국가스공사", "지역난방공사", "NAVER",
          "카카오", "LG에너지솔루션", "SK스퀘어"):
    c = next(c for c in cons if c["name"] == n)
    print(f"  {CO[n]}: {EI[c['ind']]} → {EN[c['sector']]} ({c['w'] * 100:.2f}%)")

def share(rule):
    s = defaultdict(float)
    for c in cons: s[rule(c)] += c["w"] * 100
    return s

def alt(c):               # move just four lines by hand, outside the rule
    if "유틸리티" in c["ind"]: return "유틸리티"
    if c["ind"] == "전기장비": return "산업재"
    if c["ind"] == "양방향미디어와서비스": return "통신서비스"
    if c["ind"] == "건강관리장비와용품": return "헬스케어"
    return c["sector"]

a, b = share(lambda c: c["sector"]), share(alt)
print("\nsector weights% with the four moved     by rule    moved")
for k in sorted(a, key=lambda k: -a[k]):
    if abs(a[k] - b[k]) > 0.005:
        print(f"  {EN[k]:<18}{a[k]:>22.2f} {b[k]:>8.2f}")
