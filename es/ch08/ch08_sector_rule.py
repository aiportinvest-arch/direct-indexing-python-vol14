# Capítulo 8: se vuelve a aplicar a los componentes la regla de palabras que fija el 'sector grande'.
# No se ejecuta el recolector; solo se extraen la tabla BIG y big().
import ast, json, os, sys
from collections import defaultdict
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("Falta AIPORT_ROOT. Sin el código del sitio, lea los archivos de salida en ch08/out/.")
          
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
print(f"{len(cons)} acciones, {len(groups)} subsectores,",
      f"{len(diff)} acciones difieren del sector guardado")

def hits(ind):            # todos los sectores grandes cuya palabra coincide (en orden)
    return [(b, k) for b, ks in BIG for k in ks if k in ind]

EN = dict(zip(['정보기술', '산업재', '금융', '경기소비재', '헬스케어', '소재', '필수소비재', '에너지', '통신서비스', '기타', '유틸리티'],
         ['Tecnología inf.', 'Industria', 'Finanzas', 'Consumo discrec.', 'Salud', 'Materiales', 'Consumo básico', 'Energía', 'Comunicación', 'Otros', 'Servicios públ.']))
EI = dict(zip(['전기장비', '자동차부품', '전기유틸리티', '무역회사와판매업체', '가스유틸리티', '가정용기기와용품', '상업서비스와공급품', '건강관리장비와용품', '핸드셋', '복합유틸리티', '양방향미디어와서비스', '전기제품', '반도체와반도체장비'],
         ['Equipo eléctrico', 'Autopartes', 'Eléctricas', 'Comercio y distribución', 'Gas', 'Electrodomésticos', 'Servicios comerciales', 'Equipo médico', 'Teléfonos móviles', 'Multiservicios', 'Medios interactivos', 'Productos eléctricos', 'Semiconductores']))
EW = dict(zip(['전기', '자동차', '유틸', '무역', '판매', '가스', '전기장비', '자동차부품'],
         ['eléctrico', 'automóvil', 'servicio públ.', 'comercio', 'venta', 'gas', 'Equipo eléctrico', 'Autopartes']))
CO = dict(zip(['코웨이', '에스원', '에스디바이오센서', '영풍', '한국전력', '한국가스공사', '지역난방공사', 'NAVER', '카카오', 'LG에너지솔루션', 'SK스퀘어'],
         ['Coway', 'S-1', 'SD Biosensor', 'Young Poong', 'KEPCO', 'KOGAS', 'Korea District Heating', 'NAVER', 'Kakao', 'LG Energy Solution', 'SK Square']))
print("\nsubsectores que coinciden con dos o más sectores grandes (gana el primero)")
weight = lambda g: sum(c["w"] for c in g) * 100
for ind, g in sorted(groups.items(), key=lambda x: -weight(x[1])):
    h = hits(ind)
    if len({b for b, _ in h}) > 1:
        chain = " > ".join(f"{EN[b]}({EW.get(k, k)})" for b, k in h)
        print(f"  {EI[ind]} {weight(g):.2f}%: {chain}")

print("\nacciones sin ninguna palabra que quedan en 'Otros'")
for ind, g in groups.items():
    if not hits(ind):
        who = ", ".join(CO[c["name"]] for c in g)
        print(f"  {EI[ind]}: {who} ({weight(g):.2f}%)")

print("\nlugares donde el nombre por sí solo confunde")
for n in ("한국전력", "한국가스공사", "지역난방공사", "NAVER",
          "카카오", "LG에너지솔루션", "SK스퀘어"):
    c = next(c for c in cons if c["name"] == n)
    print(f"  {CO[n]}: {EI[c['ind']]} → {EN[c['sector']]} ({c['w'] * 100:.2f}%)")

def share(rule):
    s = defaultdict(float)
    for c in cons: s[rule(c)] += c["w"] * 100
    return s

def alt(c):               # mover a mano solo cuatro líneas, fuera de la regla
    if "유틸리티" in c["ind"]: return "유틸리티"
    if c["ind"] == "전기장비": return "산업재"
    if c["ind"] == "양방향미디어와서비스": return "통신서비스"
    if c["ind"] == "건강관리장비와용품": return "헬스케어"
    return c["sector"]

a, b = share(lambda c: c["sector"]), share(alt)
print("\npeso sectorial% al mover las cuatro    con regla    movido")
for k in sorted(a, key=lambda k: -a[k]):
    if abs(a[k] - b[k]) > 0.005:
        print(f"  {EN[k]:<18}{a[k]:>22.2f} {b[k]:>8.2f}")
