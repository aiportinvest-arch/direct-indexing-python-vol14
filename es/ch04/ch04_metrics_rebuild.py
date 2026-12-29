# Capítulo 4: recalcular desde los precios los valores de la tabla ajustada por riesgo y cotejarlos con los guardados (P.etf5y).
# No se importa build_data_kr.py; solo se extrae la función metrics() con ast.
import os, sys, ast, json
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch04/out/."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); K = ROOT / "update" / "pipeline_kr"

# 1) extraer solo metrics()
src = (K / "build_data_kr.py").read_text(encoding="utf-8")
fn = [n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "metrics"]
ns = {"np": np, "pd": pd}
exec(compile(ast.Module(body=fn, type_ignores=[]), "build_data_kr.py", "exec"), ns)
metrics = ns["metrics"]

# 2) precios originales y lista sellada
EP = json.load(open(K / "cache_kr" / "etf_prices.json", encoding="utf-8"))
SEL = json.load(open(K / "cache_kr" / "etf_selection.json", encoding="utf-8"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)
name = {"069500": "KODEX 200"} | {x["code"]: x["name"] for x in SEL["chosen"]}
px = pd.DataFrame({n: ser(EP[c]["px"]) for c, n in name.items()}).dropna(subset=["KODEX 200"])
rets = px.pct_change(fill_method=None); end = px.index[-1]; st = end - pd.DateOffset(years=5)
b = rets["KODEX 200"].loc[st:end].iloc[1:]
s = ser(EP["157450"]["px"]).loc[b.index[0]:end]
rf = float((s.iloc[-1] / s.iloc[0]) ** (252 / (len(s) - 1)) - 1)

# 3) cotejar con los datos de la pantalla
t = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
P = json.loads(t[t.index("=") + 1:].rstrip().rstrip(";"))
saved = {x["sym"]: x for x in P["etf5y"]}
print(f"ventana de 5 años {b.index[0].date()} ~ {end.date()}, días de negociación {len(b)}")
print(f"sustituto de tasa libre (157450) {rf*100:.2f}% anual, guardado {saved['KODEX 200']['rf']*100:.2f}%")
print("  Sharpe Sortino  RI      TE    días  ETF")
worst = 0.0
for n in px.columns:
    m = metrics(rets[n].loc[st:end].iloc[1:], b, rf)
    ir = "   — " if np.isnan(m["ir"]) else f"{m['ir']:+.2f}"
    print(f"  {m['sharpe']:.2f}   {m['sortino']:.2f}    {ir}   {m['te']*100:5.1f}%  {m['n_days']}  {n}")
    for k in ("cagr", "vol", "sharpe", "sortino", "te", "beta", "mdd"):
        worst = max(worst, abs(m[k] - saved[n][k]))
print(f"mayor diferencia con lo guardado (7 métricas × 17 filas): {worst:.1e}")

# 4) separar en numerador y denominador el desacuerdo de baja volatilidad
lo = rets["TIGER 로우볼"].loc[st:end].iloc[1:]; d = lo - b; q = np.sqrt(252)
print("\n[Desglose] exceso medio anual / volatilidad / desviación a la baja")
for lab, x in (("TIGER 로우볼", lo), ("KODEX 200", b)):
    e = x - rf / 252; down = np.sqrt((np.minimum(e, 0) ** 2).mean()) * q
    print(f"  {e.mean()*25200:5.1f}% / {x.std()*q*100:4.1f}% / {down*100:4.1f}%  {lab}")
print(f"  diferencia media anual {d.mean()*25200:+.1f}%, tracking error {d.std()*q*100:.1f}%, ratio de información {d.mean()*252/(d.std()*q):+.2f}")

# 5) cambia el orden por Sharpe si cambia la tasa libre de riesgo
print("\n[Supuesto de tasa libre] Sharpe baja vol. / Sharpe KODEX 200")
for r0 in (0.0, rf, 0.05, 0.08, 0.10):
    f = lambda x: (x.mean() * 252 - r0) / (x.std() * q)
    print(f"  {r0*100:5.2f}% anual: {f(lo):+.2f} / {f(b):+.2f}")

# 6) anualizar con 252 días y con el calendario
g = float((1 + b).prod()); yrs = (end - b.index[0]).days / 365.25
print(f"\n[Anualización] acumulado {g:.4f}x: fórmula de 252 días {(g**(252/len(b))-1)*100:.1f}%, calendario de {yrs:.2f} años {(g**(1/yrs)-1)*100:.1f}%")

# 7) días sin precio: se pierden juntos el rendimiento de ese día y el del siguiente
print("\n[Días vacíos] rendimientos perdidos, compuesto → razón de precios, diferencia de Sharpe guardada → rellenada")
sh = lambda x: (x.mean() * 252 - rf) / (x.std() * q)
for n in px.columns:
    r = rets[n].loc[st:end].iloc[1:]; k = int(r.isna().sum())
    if not k: continue
    p = px[n].loc[st:].dropna(); r2 = px[n].ffill().pct_change(fill_method=None).loc[r.index]
    print(f"  {k} días  {float((1 + r.dropna()).prod()):.3f} → {p.iloc[-1] / p.iloc[0]:.3f}x  {saved[n]['d_sharpe']:+.3f} → {sh(r2) - sh(b):+.3f}  {n}")
