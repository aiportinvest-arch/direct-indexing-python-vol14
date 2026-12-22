# 11장: '재조정·거래비용' 화면의 카드와 표를 다시 계산하고, 5bp 로 되나눠 되살린 거래 규모를 엔진 기록과 맞춘다.
import os, sys, json, re
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch11/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
P = json.loads(re.search(r"const P=(\{.*\});", (ROOT / "assets" / "kr_data2.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350; won = lambda x: f"{x*FX/1e8:.2f}억 원" if x * FX >= 1e8 else f"{x*FX/1e4:,.1f}만 원" if x * FX < 1e6 else f"{x*FX/1e4:,.0f}만 원"

def screen(A=200000, bp=5, p=4, t=0.05, x=0.0005, y=0.0015):
    """투자금, 매매비용 bp, 연 횟수, 한 번에 바꾸는 비중, 증권거래세, 농어촌특별세"""
    yc = A * bp / 1e4 * 2 * t * p  # assets/kr_screens.js:106
    sell = A * t * p; tax = sell * (x + y)  # assets/kr_panels.js:36
    return yc, sell, tax, tax + yc

yc, sell, tax, tot = screen()
print("첫 상태(2.7억 원·5bp·분기·5%)")
print(f"  매매비용 {won(yc)}({yc/200000*100:.2f}%), 연 매도 {won(sell)}")
print(f"  거래세 {won(tax)}, 합계 {won(tot)}({tot/200000*100:.2f}%)")
print("\n연 부담(투자금 대비 %, 매매비용+거래세)")
print("거래 비중     연 1회        분기          월")
for t in (0.01, 0.05, 0.10, 0.20):
    cells = [screen(p=p, t=t) for p in (1, 4, 12)]
    print(f"{t*100:>5.0f}%   " + "".join(f"{r[0]/2000:.3f}+{r[2]/2000:.3f}".rjust(13) for r in cells))
print("\n매매비용 bp 를 바꿔도 거래세는 그대로다(분기·5%)")
for bp in (0, 5, 15, 30):
    r = screen(bp=bp); print(f"  {bp:>2}bp: 매매비용 {r[0]/2000:.3f}% + 거래세 {r[2]/2000:.3f}% = {r[3]/2000:.3f}%")

print("\n절세 백테스트 표: 거래 규모(= 비용 × 10000 / 5)와")
print("그 규모가 만드는 연 매매비용 + 거래세")
for o in P["tlh"]:
    turn = o["cost"] * 1e4 / 5; yr = o["years"]
    sold = turn / 2  # 매도와 재매수가 거의 반반이라고 두고 매도 쪽에만 거래세 0.20%
    print(f"  N={o['N']}·{-o['thr']*100:>3.0f}%:{o['n_trades']:>4}건, 규모 {turn*100:>5.1f}%, 연 {o['cost']/yr*100:.3f}% + {sold*0.002/yr*100:.3f}%")
bad = {bp: P["tlh"][0]["cost"] * bp / 5 * 1e4 / 5 for bp in (5, 10)}
print(f"\n배치만 10bp 로 바꾸면 표의 거래 규모: {bad[5]*100:.1f}% → {bad[10]*100:.1f}%(틀림)")
print(f"자료에 남은 배치 값 P.rates.cost_bp = {P['rates']['cost_bp']}(화면은 읽지 않음)")
