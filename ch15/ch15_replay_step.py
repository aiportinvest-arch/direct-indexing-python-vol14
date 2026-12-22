# 15장: 입력 훑기 재생기가 화면을 열 때 처음 값을 바꾸는가. 훑기 목록과 슬라이더 정의를 읽어 '열린 뒤 값'을 계산한다.
import os, sys, re, math
from pathlib import Path

if "AIPORT_ROOT" not in os.environ:
    print("AIPORT_ROOT 가 없다. 사이트 소스가 없으면 ch15/out/ 의 출력 파일을 읽으면 된다."); sys.exit(2)
ROOT = Path(os.environ["AIPORT_ROOT"])
rnd = lambda x: math.floor(x + 0.5)  # JS Math.round
s5 = (ROOT / "assets/kr_screens5.js").read_text(encoding="utf-8")
code = "".join((ROOT / "assets" / f"kr_screens{k}.js").read_text(encoding="utf-8") for k in ("", "2", "3", "4", "5")) + (ROOT / "src/index.html").read_text(encoding="utf-8")
lst = re.search(r"\n(\[\[3,'tR',26\].*?\])\.forEach\(\(\[id,sid,n,k\]\)", s5).group(1)
jobs = [(int(a), b, int(c)) for a, b, c in re.findall(r"\[(\d+),'(\w+)',(\d+)", lst)]

def spec(sid):  # 슬라이더 정의: 태그로 쓴 것과 배열(24번 화면)로 쓴 것
    m = re.search(rf'<input type="range" id="{sid}"([^>]*)>', code)
    if m: g = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1))); return [float(g.get(k, 1)) for k in ("min", "max", "step", "value")]
    return [float(x) for x in re.search(rf"'{sid}',([\d.]+),([\d.]+),([\d.]+),([\d.]+)\]", code).groups()]

print("화면 슬라이더 범위/간격   처음 값 단계  칸  열린 뒤")
moved = []
for scr, sid, steps in jobs:
    lo, hi, st, v = spec(sid)
    i = rnd((v - lo) / (hi - lo) * (steps - 1))  # _sw: 처음 값에 가장 가까운 단계
    new = lo + rnd((hi - lo) * i / (steps - 1) / st) * st  # _rp set(): 그 단계의 값으로 슬라이더를 옮긴다
    if abs(new - v) > 1e-9: moved.append((scr, sid, v, new))
    print(f"{scr:>4} {sid:5} {lo:g}~{hi:g} / {st:g}".ljust(26) + f"{v:>6g} {steps:>4} {i:>4} {new:>6g} {'*' if moved and moved[-1][1] == sid else ''}")
print(f"\n열기만 해도 값이 움직이는 화면: {len(moved)}개 / {len(jobs)}개\n ", [f"{a}번 {b} {c:g}→{d:g}" for a, b, c, d in moved])

def exact_steps(lo, hi, st, v):  # 처음 값을 정확히 지나는 가장 작은 단계 수(10 이상)
    for n in range(10, 400):
        if any(abs(lo + rnd((hi - lo) * i / (n - 1) / st) * st - v) < 1e-9 and i == rnd((v - lo) / (hi - lo) * (n - 1)) for i in range(n)): return n
print("종목 수 슬라이더(5~50)가 10을 정확히 지나는 가장 작은 단계 수:", exact_steps(5, 50, 1, 10))
