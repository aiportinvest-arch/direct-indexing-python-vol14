# Chapter 10: run the rejected alternatives (daily check, other substitutes, other waits) and other start dates with the engine of ch10_engine.py.
from ch10_engine import engine, two, tk, w, name

def line(label, o):
    pad = " " * (19 - len(label))
    print(f"{label}{pad}{o['n']:>4}{o['loss']*100:>7.2f}%{o['cost']*100:>7.3f}%{o['hold']*100:>7.1f}%{(o['tlh'] - o['hold'])*100:>+8.2f}%p")

print(f"{'N=100, -5%':<19}{'sales':>4}{'loss':>8}{'cost':>8}{'hold':>8}{'pretax':>10}")
line("default", engine())
line("daily check", engine(check="daily"))
for k, s in (("same sector", "same sector"), ("cash", "cash")): line(f"sub. = {k}", engine(sub=s))
for d in (1, 8, 62): line(f"wait {d} d", engine(wait=d))
hy = next(t for t in tk if name[t] == "SK hynix")
line("keep SK hynix", engine(never=(hy,)))
print(f"\nSK hynix weight {w[hy] / w[tk[:100]].sum()*100:.1f}%. Large losses with a 62-day wait:")
for x in sorted(engine(wait=62)["log"], key=lambda x: -x["loss"])[:2]:
    print(f"  {x['d'].date()} {name[x['t']]} {x['loss']*100:.1f}%")
print("\nchanging only the start date (same end date)")
for d in ("2024-12-02", "2025-01-02", "2025-04-01", "2025-07-01", "2026-01-02"):
    line(str(two.loc[d:].index[0].date()), engine(start=d))
