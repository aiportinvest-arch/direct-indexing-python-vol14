# Capítulo 10: probar las alternativas descartadas (revisión diaria, otros sustitutos, otras esperas) y otras fechas de inicio con el motor de ch10_engine.py.
from ch10_engine import engine, two, tk, w, name

def line(label, o):
    pad = " " * (19 - len(label))
    print(f"{label}{pad}{o['n']:>4}{o['loss']*100:>7.2f}%{o['cost']*100:>7.3f}%{o['hold']*100:>7.1f}%{(o['tlh'] - o['hold'])*100:>+8.2f}%p")

print(f"{'N=100, -5%':<19}{'ventas':>4}{'pérd.':>8}{'costo':>8}{'mant.':>8}{'antes':>10}")
line("base", engine())
line("revisión diaria", engine(check="diario"))
for k, s in (("mismo sector", "mismo sector"), ("efectivo", "efectivo")): line(f"sust = {k}", engine(sub=s))
for d in (1, 8, 62): line(f"espera {d} d", engine(wait=d))
hy = next(t for t in tk if name[t] == "SK hynix")
line("sin vender hynix", engine(never=(hy,)))
print(f"\nPeso de SK hynix {w[hy] / w[tk[:100]].sum()*100:.1f}%. Pérdidas grandes con espera de 62 días:")
for x in sorted(engine(wait=62)["log"], key=lambda x: -x["loss"])[:2]:
    print(f"  {x['d'].date()} {name[x['t']]} {x['loss']*100:.1f}%")
print("\ncambiando solo la fecha de inicio (mismo final)")
for d in ("2024-12-02", "2025-01-02", "2025-04-01", "2025-07-01", "2026-01-02"):
    line(str(two.loc[d:].index[0].date()), engine(start=d))
