# C 운임·통항 전처리

KCCI·SCFI·CCFI·PortWatch 원자료 정제와 가용시점 정렬 (용어·전체 실행은 [C 분석 README](../../analysis/c_external/README.md) 참고)

## 파일 구성
| 파일 | 하는 일 | 결과 (`_local/work/regime/inputs/`) |
|---|---|---|
| `pipeline.py` | 아래 세 파일을 순서대로 불러 전처리 전체 실행·저장 | `joined_features.csv`, `native_time_series.csv`, `weekly_indices.csv` |
| `market_inputs.py` | KCCI 원 XLS·PortWatch 원 기록 대사, KCCI 특징과 발표 전 7일 완전 통항창 | `kcci_original_table.csv`, `portwatch_daily_audit.csv`, `data_audit.json` |
| `weekly.py` | SCFI·CCFI 원 셀 정제, 등록일+1일 가용일 정렬 | `cleaned_weekly_indices.csv`, `raw_manifest.json`, `sheet_headers.json` |
| `native.py` | 지수 공통 실제 관측 차분·28/84일 달력 창 특징과 과거 가용일 as-of 정렬 | (`pipeline.py`가 `native_time_series.csv`로 저장) |

- `weekly.py`와 `native.py`에 같은 이름의 `native_features`가 있으나 다른 함수 (SCFI·CCFI 전용 / 지수 공통)
- `native.py`의 `asof_series`는 원 코드 이식 함수로, 현재 파이프라인에서는 쓰지 않음

## 실행
- 저장소 루트에서 `python -m analysis.c_external.runner.run c-preprocess --work-dir _local/work`
- 실행 전 [C 분석 README](../../analysis/c_external/README.md)의 비공개 입력 스냅숏을 `_local/work/regime/inputs/`에 준비
- 입력·출력은 모두 `--work-dir` 아래 `regime/inputs/`

## 주의
- 발표 가용일 등록일+1일(민감도 +8일)은 가정이며 실제 과거 빈티지는 미검증
- 결측을 0이나 부분 주간 평균으로 대체하지 않음
- 확정된 연구 스냅숏 재현용으로, 개수 확인(KCCI 201개, PortWatch 7,064행, 완전입력 192개)이 맞지 않으면 중단
- 예측용 `forecast_data.py`는 `analysis/c_external/forecast/`에 있으며, 필요한 환율·Brent·lookup은 별도 비공개 입력
