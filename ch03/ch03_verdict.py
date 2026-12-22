# 3장: 요인·ESG·액티브의 판정을 저장된 성과표(P.etf5y)에서 다시 내리고, 화면 첫 줄의 '8개·1개·1개' 를 센다.
import os, sys, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch03/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
s = (Path(os.environ["AIPORT_ROOT"]) / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(s[s.index("=") + 1:].rstrip().rstrip(";").replace("NaN", "null"))
R = [x for x in P["etf5y"] if x["status"] == "계산"]; base = next(x for x in R if x["sym"] == "KODEX 200")
ETF = [x for x in R if x is not base]

def verdict(x, d=0.10, up=0.60, dn=0.40):  # build_data_kr.py:77 과 같은 규칙
    ds = x["sharpe"] - base["sharpe"]
    return "우위" if ds >= d and x["win"] >= up else "열위" if ds <= -d and x["win"] <= dn else "구분 안 됨"

print(f"기준 KODEX 200: 샤프 {base['sharpe']:.2f}, 연 변동성 {base['vol'] * 100:.1f}%")
print(f"{'차이':>6}{'승률':>5}{'정보비율':>6}{'추적 오차':>7}  판정")
for x in sorted(ETF, key=lambda x: -x["d_sharpe"]):
    v = verdict(x); assert x["verdict"].startswith(v)
    print(f"{x['d_sharpe']:>+7.3f}{x['win'] * 100:>5.0f}%{x['ir']:>+8.2f}{x['te'] * 100:>8.1f}%  {v:<7}{x['sym']}")
cnt = lambda rows, **k: {v: sum(verdict(x, **k) == v for x in rows) for v in ("우위", "구분 안 됨", "열위")}
print("16종 합계:", cnt(ETF), "\n  → 저장된 판정과 모두 같음")

# 화면 첫 줄이 세는 요인 ETF 는 코드에 박힌 9종(kr_screens.js:50)
NINE = ["KODEX Top10동일가중", "TIGER 로우볼", "파워 고배당저변동성", "KODEX 우량주", "KODEX 모멘텀주", "KODEX 가치주", "PLUS 고배당주", "KODEX 코리아배당성장", "KODEX 고배당주"]
nine = [x for x in ETF if x["sym"] in NINE]; ten = nine + [x for x in ETF if x["sym"] == "TIGER 모멘텀"]
for name, rows in (("박힌 9종", nine), ("TIGER 모멘텀까지 10종", ten)):
    print(f"{name}: 샤프가 기준보다 큼 {sum(x['sharpe'] > base['sharpe'] for x in rows)}, 이하 {sum(x['sharpe'] <= base['sharpe'] for x in rows)}, 우위 {cnt(rows)['우위']}")
print("차이 +0.10 이상인데 우위가 아닌 것:", ", ".join(f"{x['sym']}(승률 {x['win'] * 100:.0f}%)" for x in ETF if x["d_sharpe"] >= 0.10 and verdict(x) != "우위"))

# 문턱을 조금 옮기면
print("\n샤프 문턱 / 승률 문턱 → 우위 목록")
for d, up in ((0.05, 0.60), (0.10, 0.60), (0.15, 0.60), (0.10, 0.55), (0.10, 0.65), (0.10, 0.70)):
    print(f"  {d:.2f} / {up * 100:.0f}% → " + (", ".join(x["sym"] for x in ETF if verdict(x, d, up) == "우위") or "없음"))
