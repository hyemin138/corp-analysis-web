# C 외부환경

해상운임·통항 변화가 원인인가, 운임 예측은 쓸 만한가 (담당 : 박수용)

## 분석 내용
- 국제운임·통항 데이터 전처리 (KCCI, SCFI·CCFI, PortWatch 정제·가용시점 정렬)
- 시장상태 분석 : 설명용 9상태·구간·전환, 같은 상태 기간의 통항 비교
- 운임 예측 : EUMED 28일 예측 11사양 비교와 채택 민감도 (경보용)
- 통계 검증·재현성 확인

## 파일 구성
| 폴더 | 내용 |
|---|---|
| `preprocessing/c_external/` | 운임·통항 원자료 정제 (실행 단계 `c-preprocess`) |
| `regime/` | 기존 v4.1 설명용 9상태·구간·전환·통항 비교 (`engine.py`, 실행 단계 `c-regime`) |
| `forecast/` | 기존 v5.1/R1 EUMED 28일 예측 11사양과 채택 민감도 (`forecast/README.md`) |
| `runner/` | C 실행·검증 도구 : 단계별 실행기(`run.py`), 입력·누수·계산 검증, CSV 대조, 필수 단위 테스트 |

- 실제 관측자료·결과 CSV·PDF·ZIP·키는 저장소에 올리지 않음
- `runner/`의 JSON manifest 2개는 **파일 식별자·SHA·대조 규칙만** 담고 있으며 관측 데이터가 아님
- `runner/SOURCE_CODE_MANIFEST.json`은 원 코드에서 옮긴 파일의 SHA를 기록하므로, C 코드 파일을 고치면 이 값도 함께 갱신해야 `validate`가 통과함

## 코드 원작성자와 정리 이력
- 원 연구 코드 작성 : 박수용 (원본은 팀 ZIP `06_SUPPORT_REFERENCE/code/source_reference/C/`, `FORECAST/`)
- 저장소 반영 : 팀 폴더 구조에 맞춘 import·경로 이식 (계산 코드 변경 없음)
- 가독성 정리 : `regime/engine.py`, `forecast/`의 4개 파일에 한국어 주석·함수 설명·줄 간격 추가
  - 계산 코드는 원본과 동일 (주석·설명·줄바꿈을 뺀 코드 구조(AST)가 정리 전과 같음을 확인)
  - 파일 내용이 바뀌어 `SOURCE_CODE_MANIFEST.json`의 SHA를 함께 갱신
  - 정리 전에 `prepare_lock`을 실행한 작업 폴더는 `prepare_lock`을 다시 실행해야 `c-fit` 통과 (코드 해시 기록 갱신)

## 사용 데이터
팀 ZIP은 표준 결과 전달본으로, 전체 원자료·학습 입력을 대신하지 않습니다.
C 재현에는 별도 승인받은 원 입력 스냅숏을 `_local/work/`에 준비해야 합니다.
정확한 상대경로·바이트·SHA·생성 단계는
`runner/REPRODUCTION_MANIFEST.json`의 C 입력 34개를 따릅니다.
그중 5개는 전처리/특징 생성 결과이며 15개는 원 설계 잠금 검증용입니다.

```text
_local/work/
├── regime/inputs/   # kcci_canonical.csv, kcci_original.xls,
│                   # portwatch_canonical.csv, portwatch_raw_records.csv,
│                   # selected_cases.csv, raw/의 SCFI·CCFI XLS 3개
└── forecast/
    ├── RESEARCH_DESIGN.md
    ├── inputs/     # routes.csv, weekly_indices.csv, fx_daily.csv,
    │              # brent_daily.csv, v4_information_lookup.json 등 계약 파일
    └── audit/      # 원 잠금 쌍 및 실행 후 port_amendment.json
```

검증된 기준 결과는 별도 `_local/reference/`에 manifest의 `output` 상대경로대로 둡니다.
ZIP에서 **SHA가 일치하는** 입력만 가져오려면 다음 보조 명령을 사용할 수 있습니다.
이 명령이 출력하는 부족 입력을 별도로 받아야 하며 빈 파일·유사 파일로 대체하지 않습니다.

```powershell
.venv-c/Scripts/python.exe -m analysis.c_external.runner.import_team_data <팀공유ZIP경로> --work-dir _local/work
```

## 실행 (저장소 루트, PowerShell)
전처리·시장상태는 Python 3.13, 예측은 Python 3.12를 분리합니다.
기존 수치 환경을 고정하며 `-O` 최적화는 사용하지 않습니다.

```powershell
py -3.13 -m venv .venv-c
.venv-c/Scripts/python.exe -m pip install -r analysis/c_external/runner/requirements.txt
py -3.12 -m venv .venv-c-forecast
.venv-c-forecast/Scripts/python.exe -m pip install -r analysis/c_external/forecast/requirements.txt

.venv-c/Scripts/python.exe -m analysis.c_external.runner.run verify-inputs --work-dir _local/work --phase delivered
.venv-c/Scripts/python.exe -m analysis.c_external.runner.run c-preprocess --work-dir _local/work
.venv-c/Scripts/python.exe -m analysis.c_external.runner.run c-regime --work-dir _local/work
.venv-c-forecast/Scripts/python.exe -m analysis.c_external.runner.run c-features --work-dir _local/work
```

**원 설계 잠금 쌍** `forecast/audit/design_lock.json`과
`implementation_amendment.json`을 모두 받은 경우에만 다음을 실행합니다.
`--work-dir`를 바꾸면 아래 확인 경로도 같은 위치로 바꿉니다.
하나만 있으면 입력 누락 오류이며, 둘 다 없는 새 로컬 잠금은 원 잠금 재현으로 인정하지 않습니다.

```powershell
if ((Test-Path '_local/work/forecast/audit/design_lock.json') -and
    (Test-Path '_local/work/forecast/audit/implementation_amendment.json')) {
    .venv-c-forecast/Scripts/python.exe -m analysis.c_external.runner.prepare_lock --work-dir _local/work
}
.venv-c-forecast/Scripts/python.exe -m analysis.c_external.runner.run c-fit --work-dir _local/work
.venv-c-forecast/Scripts/python.exe -m analysis.c_external.runner.run c-evaluate --work-dir _local/work
.venv-c/Scripts/python.exe -m analysis.c_external.runner.run verify-inputs --work-dir _local/work --phase generated
.venv-c/Scripts/python.exe -m analysis.c_external.runner.run validate --work-dir _local/work
.venv-c/Scripts/python.exe -m analysis.c_external.runner.run compare --work-dir _local/work --reference-dir _local/reference

.venv-c/Scripts/python.exe -m unittest discover -s analysis/c_external/runner/tests -p test_research.py
.venv-c/Scripts/python.exe -m unittest discover -s analysis/c_external/runner/tests -p test_guards.py
.venv-c-forecast/Scripts/python.exe -m unittest discover -s analysis/c_external/runner/tests -p test_forecast.py
.venv-c/Scripts/python.exe -m analysis.c_external.runner.check_package
```

출력: `_local/work/regime/inputs/`(정제·특징), `regime/analysis/`(상태·구간·전환),
`forecast/inputs/`(예측 특징), `forecast/results/`(예측·평가·통계·민감도),
`forecast/audit/`(잠금·진단), `forecast/dashboard/`(요약).
검증 상태는 work-dir의 `input_verification_c_*.json`, `validation_c.json`,
`comparison_c.json`에 남으며 오류 시 이전 PASS를 FAIL로 교체합니다.

### 팀 공유 데이터와의 대응
실행 결과 중 아래 파일은 팀 ZIP에 같은 이름으로 들어 있습니다 (행 수 일치, 팀 데이터 정리 과정에서 형식이 달라질 수 있음).

| 실행 결과 (`_local/work/` 기준) | 팀 공유 데이터 (`data/` 기준) |
|---|---|
| `regime/analysis/runs.csv`, `transitions.csv`, `state_counts.csv`, `state_profiles.csv`, `legacy_cases.csv` | `03_C_MARKET/regime/` 같은 이름 |
| `forecast/inputs/forecast_features.csv` | `04_C_FORECAST/targets/forecast_features.csv` (파일 동일) |
| `forecast/results/model_metrics.csv`, `paired_loss_tests.csv`, `regime_metrics.csv` | `04_C_FORECAST/evaluations/` 같은 이름 |
| `forecast/results/direction_intervals.csv`, `strict_four_release_subset_metrics.csv` | `04_C_FORECAST/evaluations/` 같은 이름 (파일 동일) |
| `forecast/results/predictions_with_errors.csv` | `04_C_FORECAST/predictions/predictions_with_errors.csv` |

- 데이터 없이 결과만 볼 때는 팀 ZIP의 위 파일 사용

## 기준 결과와 해석 주의
- 완전입력 192개(개발 151·이후 설명 41), 설명용 9상태, 연속 62구간, 유효 53전환을 유지합니다.
- EUMED=(2×유럽+지중해)/3, 목표는 달력 28일 후 **100×로그변화**입니다.
- 후향 주평가 80원점×11사양에서 Ridge MAE 약 14.349, Naive 약 16.455, Ridge 방향 정확도 73.75%이며 여러 비교를 보정한 뒤 우월성은 확증되지 않았습니다.
- 개발 시 고정된 사양·임계값·훈련 성숙 조건·bootstrap/HAC/Holm 절차를 변경하지 않습니다.
- 단순 로그변화와 100×로그변화, 실제 운임 수준과 회사 계약운임을 구분합니다.
- 등록일+1일 가용일(민감도 +8일)은 연구 가정이며 당시 빈티지는 미검증입니다.
- 시장상태는 자연 군집·인과적 위험등급이 아니며, 후향 예측을 미래 성능·회사 이익 예측으로 해석하지 않습니다.
- 연구 상태는 `CONDITIONAL_REVIEW`입니다.

## C 최종 HTML
- ABCD 통합 제출본에 채택된 C 개별 완성본은 **`C_dashboard.html`** (시장 변화·운임/통항·같은 상태 비교·예측 신뢰도와 출처/검산)
- 연구 관측 JSON과 전체 보고서 PDF가 내장되어 있고 공개 재배포 권한이 확인되지 않아, 팀의 데이터 미업로드 정책에 따라 **저장소에 올리지 않음**
- 담당자 박수용에게 승인된 별도 제출파일을 받아 Chrome/Edge에서 더블클릭해 열기
- 수신자는 파일의 이용조건을 확인해야 하며 HTML의 데이터를 추출·재공개하지 않음
