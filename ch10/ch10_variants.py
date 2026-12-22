# 10장: ch10_engine.py 의 엔진으로 버린 대안(매일 점검·다른 대체 보유·다른 대기 기간)과 다른 시작일을 돌린다.
from ch10_engine import engine, two, tk, w, name

def line(label, o):
    pad = " " * (19 - sum(2 if ord(ch) > 0x2E7F else 1 for ch in label))  # 한글은 두 칸
    print(f"{label}{pad}{o['n']:>4}{o['loss']*100:>7.2f}%{o['cost']*100:>7.3f}%{o['hold']*100:>7.1f}%{(o['tlh'] - o['hold'])*100:>+8.2f}%p")

print("N=100, -5%         거래 확정손실 매매비용  보유  세전차이")
line("기본 설정", engine())
line("매일 점검", engine(check="매일"))
for k in ("같은 업종", "현금"): line(f"대체 = {k}", engine(sub=k))
for d in (1, 8, 62): line(f"대기 {d}일", engine(wait=d))
hy = next(t for t in tk if name[t] == "SK하이닉스")
line("하이닉스 안 팔기", engine(never=(hy,)))
print(f"\nSK하이닉스 비중 {w[hy] / w[tk[:100]].sum()*100:.1f}%. 대기 62일의 큰 손실:")
for x in sorted(engine(wait=62)["log"], key=lambda x: -x["loss"])[:2]:
    print(f"  {x['d'].date()} {name[x['t']]} {x['loss']*100:.1f}%")
print("\n시작일만 바꾸기(끝날은 같음)")
for d in ("2024-12-02", "2025-01-02", "2025-04-01", "2025-07-01", "2026-01-02"):
    line(str(two.loc[d:].index[0].date()), engine(start=d))
