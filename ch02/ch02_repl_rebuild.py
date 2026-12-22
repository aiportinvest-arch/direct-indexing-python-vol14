# 2장: 복제 방식 화면의 표(P.repl)를 가격·구성 자료에서 다시 계산한다(build_data_kr.py:87-97 과 같은 식).
# 화면에 없는 네 값도 함께 본다: 적합 구간 오차, 실제 담은 종목 수, 최적화의 0 아닌 비중 수, 시험 구간의 완전 복제.
import os, sys, json
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import nnls

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch02/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
read = lambda p: json.loads(p.read_text(encoding="utf-8"))
def load_js(p):
    s = p.read_text(encoding="utf-8"); return json.loads(s[s.index("=") + 1:].rstrip().rstrip(";").replace("NaN", "null"))
def ser(d):
    s = pd.Series(d); s.index = pd.to_datetime(s.index); return s.sort_index().astype(float)

cons, PX, EP = read(C / "constituents.json")["cons"], read(C / "prices.json")["px"], read(C / "etf_prices.json")
w0 = pd.Series({c["code"]: c["w"] for c in cons})
stk = pd.DataFrame({c["code"]: ser(PX[c["code"]]) for c in cons if c["code"] in PX})
bp = ser(EP["069500"]["px"]); end = bp.index[-1]
two = stk.loc[stk.index >= end - pd.Timedelta(days=730)]
two = two.dropna(axis=1, thresh=int(len(two) * 0.95)).ffill().dropna(axis=1)
rt = two.pct_change().iloc[1:]; bm = bp.reindex(two.index).ffill().pct_change().iloc[1:]
tk = [c["code"] for c in cons if c["code"] in rt.columns]; wt = w0[tk] / w0[tk].sum()
sec = pd.Series({c["code"]: c["sector"] for c in cons})[tk]
mid = len(rt) // 2; FIT, TEST = slice(0, mid), slice(mid, None)
print(f"수익률 {len(rt)}일 = 적합 {mid}일 + 시험 {len(rt) - mid}일({rt.index[mid].date()}부터)")

def te(w, part):
    w = w / w.sum(); d = (rt[w.index].iloc[part] * w).sum(axis=1) - bm.iloc[part]
    return float(d.std() * np.sqrt(252) * 100)
def strat(N):
    out = {}
    for s, sw in wt.groupby(sec).sum().items():
        m = wt[sec == s].sort_values(ascending=False).iloc[:max(1, int(round(N * sw)))]
        for t, v in (m / m.sum() * sw).items(): out[t] = v
    return pd.Series(out)
def fit_nnls(names):
    return pd.Series(nnls(rt[names].iloc[FIT].values, bm.iloc[FIT].values)[0], index=names)
full = fit_nnls(tk)
print(f"1단계 NNLS(197종목): 0보다 큰 비중 {(full > 1e-9).sum()}개, 비중 합 {full.sum():.3f}\n")

saved = {r["N"]: r for r in load_js(ROOT / "src_kr" / "data2.js")["repl"]}
print(f"{'N':>4} {'방식':<6}{'적합 구간':>8}{'시험 구간':>8}{'저장값':>8}{'담은 수':>6}")
for N in (20, 50, 100, 150):
    opt = fit_nnls(full.nlargest(N).index)
    for key, name, w in (("top", "상위N", wt.iloc[:N]), ("strat", "층화", strat(N)), ("opt", "최적화", opt)):
        t = round(te(w, TEST), 2)
        print(f"{N:>4} {name:<6}{te(w, FIT):>9.2f}%{t:>9.2f}%{saved[N][key]:>9}{(w > 1e-9).sum():>7}  {'같음' if t == saved[N][key] else '다름'}")
print(f"\n완전 복제(197종목, 오늘 비중): 적합 {te(wt, FIT):.2f}%, 시험 {te(wt, TEST):.2f}%, 2년 전체 {te(wt, slice(None)):.3f}%")
o = fit_nnls(full.nlargest(50).index); o = o / o.sum()
print("상위 두 종목 비중 합: 오늘 %.1f%%, 최적화(N=50) %.1f%%" % (wt.iloc[:2].sum() * 100, o[wt.index[:2]].sum() * 100))
