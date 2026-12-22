# 12장: 화면이 끌어오지 않은 10장 백테스트 값을 '비용 후 우위 소멸' 식에 넣어 보고, 그 화면 각주의 세율 이름표를 확인한다.
import os, sys, json, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch12/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
A = Path(os.environ["AIPORT_ROOT"]) / "assets"
read = lambda n: json.loads(re.search(r"const P=(\{.*\});", (A / n).read_text(encoding="utf-8"), re.S).group(1))
KR, US = read("kr_data2.js"), read("data2.js")
nm = lambda o: f"N={o['N']}·-{o['thr']*100:.0f}%"

print("1) 각주 '세후 x%'(net_ann_pct)는 어느 세율로 계산된 값인가")
print(f"  {'':<14}{'저장값':>7}{'22/22':>8}{'32/20':>8}")
for tag, P in (("한국 판", KR), ("미국 판", US)):
    for o in P["tlh"]:
        f = lambda rl, rc: (o["loss_pct_init"] * (rl - rc) - o["cost"]) / o["years"] * 100
        print(f"  {tag} {nm(o):<10}{o['net_ann_pct']*100:>7.2f}%{f(.22, .22):>7.2f}%{f(.32, .20):>7.2f}%")
print(f"  자료에 적힌 세율: 한국 판 {KR['rates']['r_loss']}/{KR['rates']['r_liq']}, 미국 판 {US['rates']['r_loss']}/{US['rates']['r_liq']}")
print("  화면 문구의 세율:", re.search(r"\(세율 [^,]+,", (A / "kr_screens.js").read_text(encoding="utf-8")).group(0)[1:-1])

print("\n2) 백테스트 값을 순이점 식에 넣기(보수 0.30%, ETF 0.05%)")
print(f"  {'':<14}{'이점':>6}{'세전차이':>8}{'순이점':>7}{'손익분기':>8}")
for tag, P, rl, rc in (("한국 판", KR, .22, .22), ("한국 판*", KR, .32, .20), ("미국 판", US, .32, .20)):
    for o in P["tlh"]:
        y = o["years"]; a = o["loss_pct_init"] * (rl - rc) / y * 100
        p = ((1 + o["pretax_ret_tlh"]) ** (1 / y) - (1 + o["pretax_ret_hold"]) ** (1 / y)) * 100 - o["cost"] / y * 100
        print(f"  {tag:<5} {nm(o):<10}{a:>6.2f}%{p:>8.2f}%{a+p-.3+.05:>7.2f}%{a+p+.05:>8.2f}%")
print("  * 한국 판 백테스트에 세율 32/20 을 적용한 줄")
print("  세전차이 = 연복리 수익률 차이 - 매매비용")
