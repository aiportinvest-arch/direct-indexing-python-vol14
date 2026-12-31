# 다이렉트 인덱싱, 내 계좌를 증거만큼 만들어라 — 파이썬 코드판 13권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 |
|---|---|---|
| `ch01/` | 1장 내 계좌의 종목을 누가 고르고 누가 들고 있나 | ch01_by_n.py, ch01_krx.py, ch01_wholeshare.py |
| `ch02/` | 2장 지수를 흉내 내는 세 방식 | ch02_repl_rebuild.py, ch02_same_info.py, ch02_strata.py |
| `ch03/` | 3장 맞춤의 세 갈래: 요인·ESG·운용사 선택 | ch03_select_replay.py, ch03_split_years.py, ch03_verdict.py |
| `ch04/` | 4장 누적 성과와 위험조정 성과 | ch04_metrics_rebuild.py, ch04_start_shift.py, ch04_weekly_end.py |
| `ch05/` | 5장 얼마나 빠지고, 얼마나 따라갔나 | ch05_capture_win.py, ch05_drawdown.py |
| `ch06/` | 6장 결과 전에 정한 기준: 우위·구분 안 됨·열위를 같은 크기로 | ch06_inception_window.py, ch06_seal_check.py, ch06_verdict_rule.py |
| `ch07/` | 7장 종목 수와 추적 오차 | ch07_by_n.py, ch07_floor.py, ch07_sqrt_n.py |
| `ch08/` | 8장 빼는 맞춤의 대가 | ch08_exclude.py, ch08_sector_rule.py |
| `ch09/` | 9장 절세 매도의 원리: 모의로 먼저 보기 | ch09_node_check.py, ch09_rate_time.py, ch09_sim_port.py |
| `ch10/` | 10장 절세 매도의 실제: 2년 가격으로 돌려 보기 | ch10_engine.py, ch10_screen_bars.py, ch10_variants.py |
| `ch11/` | 11장 작은 계좌와 잦은 손질의 비용 | ch11_cost_screen.py, ch11_drift.py, ch11_whole_share.py |
| `ch12/` | 12장 세 방식 비교와 비용 후 우위 소멸 | ch12_backtest_link.py, ch12_node_check.py, ch12_rate_linked.py, ch12_three_screens.py |
| `ch13/` | 13장 공개 사례와 공개 연구 | ch13_evidence_filter.py, ch13_four_copies.py, ch13_won_labels.py |
| `ch14/` | 14장 내 상황에서 먼저 볼 것 | ch14_account_size.py, ch14_deduction.py, ch14_transition.py |
| `ch15/` | 15장 내 기준 만들기: 화면 여섯 개 따라 하기 | ch15_bt_rebuild.py, ch15_many_tries.py, ch15_replay_step.py, ch15_two_sharpes.py |
| `ch16/` | 16장 이 사이트가 말해 줄 수 없는 것 | ch16_bias_size.py, ch16_bias_table.py, ch16_survivor_synth.py |

각 장 폴더의 `out/` 에 저자의 환경에서 실제로 돌려 얻은 출력이 있습니다.

## 실행

환경: Python 3.10 이상(저자 환경 3.13), numpy, pandas 2.2 이상, scipy(2장 스크립트). 일부 스크립트는 Node.js(저자 환경 v24)도 씁니다(`node` 가 PATH 에 있어야 함).

```
pip install -r requirements.txt
python -B ch07/ch07_sqrt_n.py
```

- `ch07_sqrt_n.py`, `ch09_rate_time.py`, `ch12_three_screens.py`, `ch12_rate_linked.py`, `ch14_deduction.py`, `ch16_survivor_synth.py` 등은 사이트 소스 없이 돕니다. 숫자는 스크립트가 만드는 가상 자료이거나 설명용 가정입니다. `ch10_variants.py` 는 같은 폴더의 `ch10_engine.py` 를, `ch12_node_check.py` 와 `ch09_node_check.py` 는 `node` 를 씁니다.
- 나머지 스크립트는 환경변수 `AIPORT_ROOT`(사이트 소스 루트: `src/`, `src_kr/`, `assets/`, `update/pipeline_kr/` 를 가진 폴더)를 지정해야 돕니다. 이 저장소에는 사이트 소스와 수집 자료가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2 로 끝납니다. 이때는 각 `out/` 의 출력을 읽으십시오.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B` 로 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
