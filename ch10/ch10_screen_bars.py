# 10장: 절세 매도 백테스트 화면의 막대 일곱 개를 저장된 P.tlh 로 다시 계산한다(assets/kr_screens.js:99 의 식).
import os, sys, re, json
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
txt = (Path(os.environ["AIPORT_ROOT"]) / "assets" / "kr_data2.js").read_text(encoding="utf-8")
P = json.loads(re.search(r"const P=(\{.*\});", txt, re.S).group(1))

def screen(o, rl, rc, fe):
    L = o["loss_pct_init"]; sv = L * rl; df = L * rc; cs = o["cost"]
    pre = o["pretax_ret_tlh"] - o["pretax_ret_hold"]; fee = fe * o["years"]
    return [L, sv, -df, -cs, pre, -fee, sv - df - cs + pre - fee]

LAB = ["확정 손실", "줄인 세금", "청산 때 늘 세금", "매매비용", "세전 성과 차이", "제공 보수", "합계"]
print("기본 화면(N=100, -5%, 세율 22%/22%, 보수 0.20%)")
for k, v in zip(LAB, screen(P["tlh"][0], .22, .22, .002)): print(f"  {v*100:>7.2f}%  {k}")

print("\n합계        0%/0%   22%/22%  32%/20%  0이 되는 세율 차이")
for x in P["tlh"]:
    row = [screen(x, rl, rc, .002)[-1] for rl, rc in ((0, 0), (.22, .22), (.32, .20))]
    need = -row[0] / x["loss_pct_init"]  # (손실 상쇄 세율 - 청산 세율) × 확정 손실 = 모자란 몫
    print(f"N={x['N']} {-x['thr']*100:>3.0f}%" + "".join(f"{v*100:>8.2f}%" for v in row) + f"{need*100:>9.1f}%p")
o = P["tlh"][0]; z = (o["cost"] + .002 * o["years"]) / o["loss_pct_init"]
print(f"세전 차이가 0이었다면 첫 줄에 필요한 세율 차이는 {z*100:.1f}%p")

i = round(32 / 45 * 23); rp = round(i / 23 * 45)  # 재생 상자는 세율 0~45%를 24칸으로 나눈다
m = screen(o, rp / 100, .20, .002)
print(f"\n재생 상자의 첫 값: {rp}%, 줄인 세금 {m[1]*100:.1f}%, 청산 때 {-m[2]*100:.1f}%")
