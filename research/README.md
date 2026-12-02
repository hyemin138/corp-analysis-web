# A 기업진단 · C 외부시장 연구 코드

기존 연구의 최종 채택 코드를 오프라인 재현용으로 이관했다. A 재무 계산, C 설명용 시장 상태, C EUMED 예측을 독립 실행한다. B 담당자 소스와 ABC·BC 교차분석은 포함하지 않는다. 기존 대시보드는 변경하지 않는다.

PR #3의 코드 범위·A FY 입력 준비·기존 검증 재사용·팀 병합 전 확인사항은 [최종 검토와 병합 안내](PR3_MERGE_REVIEW.md)를 따른다. Ready for review는 연구 최종 승인이나 main 병합을 뜻하지 않는다.

## 설치

저장소 루트에서 실행한다. 원자료·출력은 Git에서 제외한 `_local/work`에 준비한다. Python은 이미 설치되어 있어야 한다. API 키나 유료 서비스는 필요 없다.

```powershell
py -3.13 -m venv _local/core-venv
_local/core-venv/Scripts/python.exe -m pip install -r research/requirements.txt
py -3.12 -m venv _local/forecast-venv
_local/forecast-venv/Scripts/python.exe -m pip install -r research/c_market/forecast/requirements.txt
```

환경을 나누는 이유: 원 연구의 A·C 상태 분석은 NumPy 2.2.6/pandas 2.2.3, 예측은 NumPy 2.3.5/pandas 3.0.1이다. 같은 식도 분포 경계의 엄격 부등호와 동률 정렬은 버전에 영향을 받았다. 원 임계값이나 라벨 규칙을 변경해 맞추지 않는다. Python 실행 파일 이름은 각자 설치에 맞추고 버전은 유지한다.

## 입력 준비와 실행

[입력 계약](RESEARCH_DATA_REQUIREMENTS.md)에 있는 파일을 연구자료 담당자로부터 별도로 받는다. GitHub에는 원자료나 연구 스냅샷이 없다. 부족한 입력으로 전체 재현이 가능한 것처럼 표시하지 않는다. [A 상세](a_company/README.md)와 [C 상세](c_market/README.md)에 입력·출력 관계가 있다.

```powershell
# 전달본108파일 사전 검사: 생성 파일10개는 아직 요구하지 않음
_local/core-venv/Scripts/python.exe -B -m research.run verify-inputs
# A: 원문 추출과 채택 입력의 지표/분해를 각각 실행 (아래 경계 설명 참고)
_local/core-venv/Scripts/python.exe -B -m research.run a-legacy
_local/core-venv/Scripts/python.exe -B -m research.run a-dart
_local/core-venv/Scripts/python.exe -B -m research.run a-preprocess
_local/core-venv/Scripts/python.exe -B -m research.run a-metrics
_local/core-venv/Scripts/python.exe -B -m research.run a-analyze
_local/core-venv/Scripts/python.exe -B -m research.run validate --area a

# C: 원 XLS·통항 취득행 대사 → 고정 상태 → 예측 특징 → 기존 모델 재실행 → 평가
_local/core-venv/Scripts/python.exe -B -m research.run c-preprocess
_local/core-venv/Scripts/python.exe -B -m research.run c-regime
_local/forecast-venv/Scripts/python.exe -B -m research.run c-features
# 기존 설계 잠금 두 파일을 함께 받은 경우에만 다음 명령 실행
_local/forecast-venv/Scripts/python.exe -B -m research.prepare_lock
_local/forecast-venv/Scripts/python.exe -B -m research.run c-fit
_local/forecast-venv/Scripts/python.exe -B -m research.run c-evaluate
_local/core-venv/Scripts/python.exe -B -m research.run validate --area c
# 생성 파일10개 사후 검사와 별도 전달받은 기준 CSV 검증 (A/C 각각 --area 가능)
_local/core-venv/Scripts/python.exe -B -m research.run verify-inputs --phase generated
_local/core-venv/Scripts/python.exe -B -m research.run compare --reference-dir _local/reference
```

**A 단계 경계:** 원문 추출 코드는 4개사 FY/M9와 직접3개사를 검산한다. 지표 단계는 별도 전달받은 `metric_inputs/financial_panel.csv`(채택 FY 원금액·판본·분류)를 입력으로 쓴다. 원문 추출표를 보조기업까지 포함한 이 채택 FY 파일로 자동 병합하는 코드는 이번 패키지에 없다. `a-analyze`도 전달받은 최종 `inputs/financial_panel.csv`를 읽으며, `validate --area a`가 생성 지표 패널과 이 최종 패널을 전열 대조한다. 원문 추출→110행 자동 조립 전체가 포함됐다는 의미가 아니다. [A 단계·기간·단위](a_company/README.md)를 확인한다.

이 명령 예시는 Windows PowerShell용이다. 각 명령의 `--work-dir <폴더>`는 **입력과 출력의 공통 루트**다. 다른 원 연구 작업 폴더를 지정하지 않는다. `.env.example`은 설명용이며 자동 로딩하지 않는다. `TAEWOONG_WORKDIR`는 모듈 직접 호출에 쓰고, **runner와 prepare_lock은 이를 읽지 않고 --work-dir 또는 기본 _local/work를 사용한다**. 준비된 동일 스냅샷의 단계별 출력 사본은 덮어쓴다. `-O`는 금지한다(원 코드 assert 보존; runner가 -O를 거부). 라이브 수집·모델 개선은 하지 않는다.

## 테스트와 공개 전 검사

```powershell
_local/core-venv/Scripts/python.exe -B -m unittest discover -s research/tests -p test_research.py -v
_local/core-venv/Scripts/python.exe -B -m unittest discover -s research/tests -p test_guards.py -v
_local/forecast-venv/Scripts/python.exe -B -m unittest discover -s research/tests -p test_forecast.py -v
_local/core-venv/Scripts/python.exe -B -m research.check_package
_local/core-venv/Scripts/python.exe -m pip check
_local/forecast-venv/Scripts/python.exe -m pip check
```

Fixture는 합성 자료다. 테스트 통과와 실제 연구 결과 재현은 구분한다. `validate`는 확보된 최종 스냅샷 전용이며 다른 기간 자료의 일반 품질 검사기가 아니다. [재현 결과](RESEARCH_REPRODUCIBILITY.md), [선별 기준](RESEARCH_CODE_SELECTION.md), [원본 인벤토리](RESEARCH_CODE_INVENTORY.md), [인계](RESEARCH_GITHUB_HANDOFF.md)를 참고한다.

`verify-inputs --phase delivered`가 기본값이며 `--phase generated`는 생성10개만, `--phase all`은118개 전체를 검사한다. manifest의 generated_by가 생성 단계를 표시한다. 원 잠금이 없거나 현재 패키지가 생성한 새 잠금이면 원 사슬 전용15항목은 SKIPPED_NO_ORIGINAL_LOCK으로 남는다. 새 잠금은 code_hash가 현재 이관 모델 코드와 일치하는 파일로 식별하며 원 잠금으로 간주하지 않는다. 비교·검산 보고서는 시작 시 RUNNING, 예외 시 FAIL로 교체해 이전 PASS를 남기지 않는다.

## 해석 범위

연구 상태는 **CONDITIONAL_REVIEW**, 팀 공동 확인 전이다. 영업이익·총이익 분해는 회계 항등식이며 가격·물량·관리 실패의 인과분해가 아니다. 현금흐름의 채권 조정은 운전자본 변화의 하위항목이다. C 상태는 설명용이며 전환은 구조적 변화점이 아니다. 예측은 시장 EUMED의 달력 28일 로그변화율을 대상으로 하며 회사 이익 예측이 아니다. 관찰된 개선에도 다중비교 후 모델 우월성은 확증되지 않았다. 과거68/62예측행은 미복구다. 실제 과거 공개 시각과 미사용 미래기간 성능은 검증하지 못했다.
