# Chapter 11: recompute the target gap of whole-share buying with the same formula as screen function r4,
# and measure how much the rejected alternative (buying one more share at a time with leftover cash) shrinks it.
import os, sys, json, re, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT is not set. Without the site source, read the output files in ch11/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
D = json.loads(re.search(r"const D\s*=\s*(\{.*\});", (ROOT / "src_kr" / "data.js").read_text(encoding="utf-8"), re.S).group(1))
FX = 1350
won = lambda x: f"KRW {x*FX/1e9:.3f}B" if x * FX >= 1e9 else f"KRW {x*FX/1e6:,.2f}M"
NM = {"SK하이닉스": "SK hynix", "삼성전기": "Samsung Electro-Mech.", "삼성SDI": "Samsung SDI", "현대모비스": "Hyundai Mobis"}

def buy(a, N, topup=False):
    """account a (dollars), top N stocks. gap = (sum of weight gaps + cash ratio) / 2, same as src/index.html:209-213"""
    T = D["top"][:N]; sw = sum(t["w"] for t in T); tgt = [a * t["w"] / sw for t in T]; px = [t["px"] for t in T]
    sh = [math.floor(g / p) for g, p in zip(tgt, px)]; cash = a - sum(s * p for s, p in zip(sh, px))
    while topup:  # buy one more share of the affordable stock that cuts the gap most
        best = min(((abs(tgt[i] - (sh[i] + 1) * px[i]) - abs(tgt[i] - sh[i] * px[i]) - px[i], i) for i in range(N) if px[i] <= cash), default=(0, None))
        if best[1] is None or best[0] >= -1e-9: break
        sh[best[1]] += 1; cash -= px[best[1]]
    dev = (sum(abs(g - s * p) for g, s, p in zip(tgt, sh, px)) / a + cash / a) / 2
    return dev, cash, sum(s == 0 for s in sh), sh

print(f"as of {D['asof']}, top {len(D['top'])} stocks by weight, US$1 = KRW {FX:,}")
a0 = round(math.exp(9.9)); dev, cash, zero, sh = buy(a0, 50)
print(f"first state: account {won(a0)}, 50 stocks → gap {dev*100:.2f}%")
print(f"  cash {won(cash)} ({cash/a0*100:.2f}%), stocks that cannot be bought: {zero}")
T = D["top"][:50]; sw = sum(t["w"] for t in T); gap = sorted(((t["w"] / sw - s * t["px"] / a0, t["t"], t["px"]) for t, s in zip(T, sh)), reverse=True)
for g, n, p in gap[:4]: print(f"    short {g*100:.2f}%p: {NM.get(n, n)} (1 share {won(p)})")
print(f"\n{'sld':<5}{'account':>11}{'gap':>10}{'no':>4} |{'top-up':>10}{'cash':>8}")
for s in (8.5, 9.5, 9.9, 10.5, 11.0, 12.0, 13.1):
    a = round(math.exp(s)); d1, c1, z1, _ = buy(a, 50); d2, c2, z2, _ = buy(a, 50, True)
    assert abs(d1 - c1 / a) < 1e-12  # with rounding down only, gap equals cash ratio
    print(f"{s:<5}{won(a):>11}{d1*100:>9.2f}%{z1:>4} |{d2*100:>9.2f}%{c2/a*100:>7.2f}%")
print("\nby number of stocks (accounts KRW 26.91M / KRW 220M, whole shares)")
for N in (10, 20, 30, 50, 75, 100):
    x, y = buy(a0, N), buy(round(math.exp(12)), N)
    print(f"  N={N:<4}{x[0]*100:>7.2f}% (cannot buy {x[2]:>2})  /{y[0]*100:>6.2f}% ({y[2]})")
print("\nfrom these amounts the gap never exceeds the limit again (50 stocks)")
grid = [round(math.exp(8.5 + k / 100)) for k in range(0, 521)]
for lim in (0.10, 0.05, 0.02, 0.01):
    over = [k for k, a in enumerate(grid) if buy(a, 50)[0] > lim]
    print(f"  {lim*100:>4.0f}% or less: " + (f"from {won(grid[over[-1]+1])}" if over[-1] + 1 < len(grid) else "none in range"))
d23, c23, z23, _ = buy(round(math.exp(10.3)), 50)
print(f"\nfirst state of the 'by account size' screen ({won(round(math.exp(10.3)))})")
print(f"  gap {d23*100:.1f}%, cash {won(c23)}, cannot buy {z23}")
