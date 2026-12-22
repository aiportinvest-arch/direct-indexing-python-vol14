# 10장: 절세 매도 엔진을 처음부터 다시 써서 사이트에 저장된 P.tlh 와 맞추고, 세전 차이가 어느 매도에서 왔는지 쪼갠다.
# 배치 파일은 import 하지 않는다(실행하면 자료를 덮어쓴다). 가격·구성 자료만 읽는다.
import os, sys, json, re
from pathlib import Path
import numpy as np, pandas as pd

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch10/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"]); C = ROOT / "update" / "pipeline_kr" / "cache_kr"
load = lambda n: json.loads((C / n).read_text(encoding="utf-8"))
cons = load("constituents.json")["cons"]; PX = load("prices.json")["px"]
sec = {c["code"]: c["sector"] for c in cons}; name = {c["code"]: c["name"] for c in cons}

def ser(d):
    s = pd.Series(d, dtype=float); s.index = pd.to_datetime(s.index)
    return s.sort_index()

B = ser(load("etf_prices.json")["069500"]["px"])  # KODEX 200
two = pd.DataFrame({c["code"]: ser(PX[c["code"]]) for c in cons if c["code"] in PX})
two = two.loc[two.index >= B.index[-1] - pd.Timedelta(days=730)]
two = two.dropna(axis=1, thresh=int(len(two) * 0.95)).ffill().dropna(axis=1)
B = B.reindex(two.index).ffill()
tk = [c["code"] for c in cons if c["code"] in two]
w = pd.Series({c["code"]: c["w"] for c in cons})[tk]; w /= w.sum()

def sub_returns(kind, t, r, rb):
    """판 종목 t 대신 들고 있을 것의 일간 수익률"""
    peers = [x for x in tk if sec[x] == sec[t] and x != t]
    if kind == "같은 업종" and peers:
        return (r[peers] * (w[peers] / w[peers].sum())).sum(axis=1).to_numpy()
    return np.zeros(len(rb)) if kind == "현금" else rb

def engine(N=100, thr=0.05, check="월말", sub="KODEX 200", wait=31, start=None, never=()):
    px = two.loc[start:, tk[:N]]; dates = px.index
    r = two.loc[start:].pct_change().fillna(0); rb = B.loc[start:].pct_change().fillna(0).to_numpy()
    month_end = set(pd.Series(dates, index=dates).groupby(dates.to_period("M")).max())
    val = np.zeros(len(dates)); hold = np.zeros(len(dates)); turn = 0.0; log = []
    for t in px:  # 종목끼리 돈이 오가지 않아 따로 돌려도 된다
        p = px[t].to_numpy(); w0 = w[t] / w[tk[:N]].sum(); sr = sub_returns(sub, t, r, rb)
        sh = w0 / p[0]; basis = p[0]; cash = 0.0; hold += w0 / p[0] * p
        for i, d in enumerate(dates):
            if i and cash:
                cash *= 1 + sr[i]
                if (d - log[-1]["d"]).days >= wait:  # 되사기: 못 따라간 만큼 주식 수가 준다
                    log[-1]["miss"] = (cash - sh0 * p[i]) / p[i] * p[-1]
                    sh, basis, cash, turn = cash / p[i], p[i], 0.0, turn + cash
            if i and sh and (check == "매일" or d in month_end) and p[i] / basis - 1 <= -thr and t not in never:
                log.append({"d": d, "t": t, "loss": (basis - p[i]) * sh, "miss": None})
                sh0 = sh; cash = sh * p[i]; turn += cash; sh = 0.0
            val[i] += sh * p[i] + cash
    rv, rh = np.diff(val) / val[:-1], np.diff(hold) / hold[:-1]
    return dict(n=len(log), log=log, loss=sum(x["loss"] for x in log), cost=turn * 5e-4,
                tlh=val[-1] / val[0] - 1, hold=hold[-1] / hold[0] - 1, te=np.std(rv - rh, ddof=1) * 252 ** .5)

if __name__ == "__main__":
    txt = (ROOT / "src_kr" / "data2.js").read_text(encoding="utf-8")
    saved = json.loads(re.search(r"const P=(\{.*\});", txt, re.S).group(1))["tlh"]
    print(f"{len(tk)}종목, {two.index[0].date()}~{two.index[-1].date()} ({len(two)}거래일)")
    print("\n설정       거래 확정손실 매매비용  보유   세전차이 저장값")
    for s in saved:
        o = engine(s["N"], s["thr"]); pairs = [(o["n"], s["n_trades"]), (o["loss"], s["loss_pct_init"]), (o["cost"], s["cost"]),
            (o["tlh"], s["pretax_ret_tlh"]), (o["hold"], s["pretax_ret_hold"]), (o["te"], s["te_vs_hold"])]
        same = all(abs(a - b) < 1e-9 for a, b in pairs)
        print(f"N={s['N']} {-s['thr']*100:>3.0f}%{o['n']:>5}{o['loss']*100:>7.2f}%{o['cost']*100:>7.3f}%{o['hold']*100:>7.1f}%"
              f"{(o['tlh'] - o['hold'])*100:>+7.1f}%p {'같음' if same else '다름'}")
    log = engine()["log"]; back = [x for x in log if x["miss"] is not None]
    by = pd.Series([x["d"].strftime("%Y-%m") for x in log]).value_counts()
    print(f"\nN=100, -5%: 매도 {len(log)}건, 되산 것 {len(back)}건")
    print("  매도가 많은 달:", ", ".join(f"{m} {n}건" for m, n in by.head(3).items()))
    print(f"  되살 때 주식 수가 준 경우 {sum(x['miss'] < 0 for x in back)}건")
    print(f"  모자란 주식의 끝날 가치 합계 {sum(x['miss'] for x in back)*100:+.1f}%p")
    for x in sorted(back, key=lambda x: x["miss"])[:3]:
        print(f"    {x['d'].date()} {name[x['t']]} {x['miss']*100:+.2f}%p")
    t100 = tk[:100]; r2 = two[t100].iloc[-1] / two[t100].iloc[0] - 1; rb = B.iloc[-1] / B.iloc[0] - 1
    ct = (r2 * w[t100] / w[t100].sum()).sort_values(ascending=False)
    print(f"\n보유 계좌 {ct.sum()*100:.1f}%, KODEX 200 {rb*100:.1f}%")
    print("  기여:", ", ".join(f"{name[t]} {v*100:.1f}%p" for t, v in ct.head(2).items()))
    print(f"  100종목 중 KODEX 200보다 더 오른 종목 {int((r2 > rb).sum())}개")
