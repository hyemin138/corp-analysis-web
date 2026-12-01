# 연구 코드 인벤토리

이 표는 원 자산 탐색의 부록이다. INCLUDE만 실제 업로드 코드이며 나머지는 업로드되지 않는다. SHA가 같은 원본/검수 사본은 계산 중복을 피하려고 한 경로만 INCLUDE로 채택하고 나머지를 보존/제외했다.

알려진 연구 폴더의 최상위 Python 후보만 확인했다. 전체 PC 검색·원자료 재수집을 하지 않았다. 아래의 INCLUDE는 원 파일 전체가 아니라 SOURCE_CODE_MANIFEST에 기재된 함수/상수 또는 모듈 범위이다. 혼합 원본은 전체 복사하지 않았다. 모든 원본은 그대로 남아 있다.

원본 경로는 캡스톤 자산 루트 기준이며 개인 절대경로가 아니다. 전체 원본 SHA·이관 SHA·채택 심볼·수정 이유는 [SOURCE_CODE_MANIFEST.json](SOURCE_CODE_MANIFEST.json)에 있다. 짧은 해시는 파일 판본 식별용이다. 실제 사용 여부는 최종 v4.1/v5.1/R1/독립 검수 release와의 계산/산출물 대조를 기준으로 판정했다.

입출력의 상세 컬럼과 판본은 [입력 계약](RESEARCH_DATA_REQUIREMENTS.md), 검증 범위는 [재현 결과](RESEARCH_REPRODUCIBILITY.md)에 연결한다. 표의 LOCAL_ARCHIVE는 기존 파일을 이동했다는 뜻이 아니라 원 위치를 이력으로 보존했다는 뜻이다. 새로 만든 runner·경로 설정·검산·합성 테스트는 원본 코드인 것처럼 표시하지 않는다.

|원본 경로|영역|기능/선별|Git 반영|입력 → 출력|판본 SHA12|QA|채택/제외 이유|
|---|---|---|---|---|---|---|---|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/build.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`2a7861da74d2`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/coordinator_verify.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`3156d9f2c203`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/finalize_delivery.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`7689f55db791`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/financial_extra.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`164d677f7056`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/financial_protect.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`f1263ea42b0a`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/financial_validate.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`9dde2d94ecda`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/package_delivery.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`5e7593620bd8`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/report_pdf_renderer.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`a1eeed06d3e3`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/report_portable_check.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`e5248745d192`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/report_update_tmp.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`1e5faf83ed5f`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/reports.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`2991618d50a0`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`TAEWOONG_PROFITABILITY_DEEP_DIVE/code/stage_context.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`da05b1277044`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`TAEWOONG_RESEARCH_FINALIZATION_V2/review_20261124/code/apply_qa.py`|A|analysis; peer limitation amendment only|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`1aaa3de596e4`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`TAEWOONG_RESEARCH_FINALIZATION_V2/review_20261124/release/references/deep_code/build.py`|A|analysis; read, save, num, main|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`2a7861da74d2`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`TAEWOONG_RESEARCH_FINALIZATION_V2/review_20261124/release/references/deep_code/coordinator_verify.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`3156d9f2c203`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`TAEWOONG_RESEARCH_FINALIZATION_V2/review_20261124/release/references/deep_code/financial_extra.py`|A|analysis; module|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`164d677f7056`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`TAEWOONG_RESEARCH_FINALIZATION_V2/review_20261124/release/references/deep_code/financial_validate.py`|A|validation; module|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`9dde2d94ecda`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_cluster_v2/code/a_amend_optional_data.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`6603d956977e`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/a_collect.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`ce8fd5483f19`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/a_data.py`|A|preprocessing; METRICS, PATS, sha, number|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`2c42fb01d70d`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_cluster_v2/code/a_finalize.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`5a39e486c431`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/a_inspect.py`|A|preprocessing; norm, tables|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`883c8146f5da`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_cluster_v2/code/a_interpretation.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`f3c4d4e42a40`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/a_interpretation_finalize.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`0dc66b0bcf72`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/a_metadata.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`e6921930f52b`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/a_metadata_finalize.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`fb28bc1f2740`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/a_model.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`7ae6be9f2ed1`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/a_report.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`a13d5911b562`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/a_run.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`3c9fb3b6b6ee`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/a_source_review.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`52cc58d5e6fb`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/c_cluster.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`2b232b02ce40`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/c_reports.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`0bded007822c`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/c_support.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`253027c2c652`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/c_support_validate.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`1493602e9c59`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/c_validate.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`bb9b5cbc9aa1`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/check_delivery.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`bfa708b32564`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/package_delivery.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`735abd7031fc`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_ac_cluster_v2/code/protect_previous.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`2a3c91b77717`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/refresh_weekly_manifest.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`8d17496bc5bd`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/render_report.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`8188c548b87a`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/w3_build.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`a7f9a61a1b4b`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/w3_core.py`|C|preprocessing; sha, clean, dump, save|INCLUDE|운임·통항·시계열 → C 특징/상태/예측/평가|`2697be6aa7fa`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_cluster_v2/code/w3_presentation.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`0e0ee0eb1f1b`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_cluster_v2/code/w3_reports.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`bda4f28b5672`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/w3_validate.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`e775dcb169f9`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_cluster_v2/code/weekly_discovery.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`382b14e478aa`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_competitor_market_v3/code/a_build.py`|A|preprocessing; METRICS, RAW, read, sha|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`91f4c7b830c3`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_competitor_market_v3/code/a_editorial_verify.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`cac435cc8183`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/a_figures.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`601b229d83a4`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/a_inspect_inputs.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`9771c3a74810`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/a_prepare.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`63175b291cad`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/a_report.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`bf89d74a2f15`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/a_validate.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`2bbae10b6793`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/build_handoff.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`6379fb98a616`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_ac_competitor_market_v3/code/c_build.py`|C|preprocessing; native_features, asof_series|INCLUDE|운임·통항·시계열 → C 특징/상태/예측/평가|`499183c6f7b7`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_competitor_market_v3/code/c_report.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`17d9f71807e9`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/c_validate.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`30e0c1184324`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/check_delivery.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`ba6bb3c525cd`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_competitor_market_v3/code/inventory.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`2a45653ae185`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_competitor_market_v3/code/package_delivery.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`22b5176e5a3f`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_ac_competitor_market_v3/code/protect_v2.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`7657586c97ae`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_competitor_market_v3/code/render_report.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`788b67ff60b0`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_extended_analysis/src/a_build.py`|A|preprocessing; offline financial extraction|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`d702f2b3f4c7`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_extended_analysis/src/a_collect.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`25202c91d281`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_extended_analysis/src/a_extract.py`|A|preprocessing; offline financial extraction|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`5226bd6cd67f`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_extended_analysis/src/a_report.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`dd954cb91544`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_extended_analysis/src/a_validate.py`|A|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`759c3a4a3bc5`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_extended_analysis/src/c_market_regime.py`|C|preprocessing; ROUTES, PORTS, audit_inputs, weekly_flows|INCLUDE|운임·통항·시계열 → C 특징/상태/예측/평가|`4ab4e96f3b36`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_ac_extended_analysis/src/c_reports.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`72225ac4dee3`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_extended_analysis/src/c_validate.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`e76fae23712e`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_ac_extended_analysis/src/crosscheck.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`b8e69f6011d3`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_extended_analysis/src/delivery.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`cf6453dcd90b`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_ac_extended_analysis/src/render_report.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`16ad1c3ebc8a`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_business_market_rootcause/code/INVENTORY_build.py`|공통/혼합|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`2b8322208ceb`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_business_market_rootcause/code/build_ch123.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`8a800880482b`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_business_market_rootcause/code/finance_build.py`|A|preprocessing; COMPANIES, patterns, PAIRS, number|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`33b52d7c3c09`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_business_market_rootcause/code/finance_sources.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`da255ece9b21`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_business_market_rootcause/code/finance_tables.py`|A|preprocessing; doc, clean, tables|INCLUDE|공시·금액패널 → A 전용 CSV/검산|`a8ef51d32717`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_business_market_rootcause/code/package_delivery.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`67fd32c89184`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_business_market_rootcause/code/quarterly_target.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`38c221031d6d`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_business_market_rootcause/code/render_report.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`c443abc497f0`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_business_market_rootcause/code/separate_check.py`|A|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`ade3cf111cfc`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_business_market_rootcause/code/synthesis.py`|공통/혼합|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`d37dabbb70d3`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_business_market_rootcause/code/verify_delivery.py`|공통/혼합|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`7915fc1f4865`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/analyze_forecasts.py`|C|forecast; module|INCLUDE|운임·통항·시계열 → C 특징/상태/예측/평가|`16edfb958f1e`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_c_forecast_v5/code/asof_fixed_train.py`|C|forecast; module|INCLUDE|운임·통항·시계열 → C 특징/상태/예측/평가|`e0f5334bf2fe`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_c_forecast_v5/code/audit_assets.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`6e422323ed6a`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/build_handoff.py`|C|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`a0ae7659fe28`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_c_forecast_v5/code/build_reports.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`0b9a186ef42c`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/check_delivery.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`e94fe9515e93`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_forecast_v5/code/correct_interval.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`fab01da86f83`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/extract_legacy.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`70c3e7b11724`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/fetch_runtime.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`844cc2921f42`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_forecast_v5/code/forecast_data.py`|C|forecast; module|INCLUDE|운임·통항·시계열 → C 특징/상태/예측/평가|`aacb28265691`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_c_forecast_v5/code/forecast_models.py`|C|forecast; module|INCLUDE|운임·통항·시계열 → C 특징/상태/예측/평가|`343e752cd5cb`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_c_forecast_v5/code/legacy_replay.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`b6480e540e06`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/lineage_checks.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`ecddec15b0aa`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/make_figures.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`8b1e9c1d71fb`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/package_delivery.py`|C|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`ff0787fe2a03`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_c_forecast_v5/code/polish_narrative.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`c4ca57f04e8d`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_forecast_v5/code/prepare_inputs.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`cb73d67ca4d1`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/render_pdf_pages.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`83e20d93ed7f`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/render_report.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`8acf67be7005`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/reproduce_core.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`0931d4696a68`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/self_verify.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`c30c39c04404`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/verify_derived_reproduction.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`05847ec0d357`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_forecast_v5/code/write_audit_reports.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`e31fa6b51d03`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_regime_v4/code/bootstrap.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`17670cb1387a`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_regime_v4/code/build_final_report.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`d3db69e6a411`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_regime_v4/code/check_delivery.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`91e3a1b24bf2`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_regime_v4/code/engine_analysis.py`|C|regime; module|INCLUDE|운임·통항·시계열 → C 특징/상태/예측/평가|`818b6b211c91`|작성자 재실행·원본 SHA/결과 대조|채택 부분만 이관; 나머지 원본은 보존|
|`taewoong_c_regime_v4/code/engine_build.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`538144c1b8c2`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_regime_v4/code/engine_figures.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`c12dc95910ba`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_regime_v4/code/engine_verify.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`a431aee5f81e`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_regime_v4/code/explain_date.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`4aa8bdfea1d4`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_regime_v4/code/package_delivery.py`|C|교차/통합 또는 혼합 배포|OUT_OF_SCOPE|혼합 입력 → 혼합 보고/패키지|`88d584875295`|실행하지 않음|A·C 독립 계산에 불필요한 B/ABC/BC 또는 통합 작업|
|`taewoong_c_regime_v4/code/query_build.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`c17c3fa6e259`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_regime_v4/code/query_finalize.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`6d08ceb75ba0`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_regime_v4/code/query_integration.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`ae688e722bf2`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_regime_v4/code/query_refresh_integration.py`|C|보조 실행/포장|EXCLUDE|원 작업 환경 전용|`255d0d6660d3`|재실행하지 않음|중복·일회성 또는 배포/표현 보조|
|`taewoong_c_regime_v4/code/query_render.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`167b29115028`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_regime_v4/code/render_report.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`aa237256b5b7`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|
|`taewoong_c_regime_v4/code/run_tests.py`|C|이전 수집·실험·보고·QA|LOCAL_ARCHIVE|과거 입력/결과 → 이력·검수|`48c80d6ed6a1`|기존 QA/설계 이력 보존; 이번 업로드 실행 대상 아님|최종 수치 재현은 선별 함수·새 검산으로 처리; 군집·과거 미복구 예측 실행 제외|

분류 수: {"EXCLUDE": 34, "LOCAL_ARCHIVE": 58, "OUT_OF_SCOPE": 12, "INCLUDE": 19}. 같은 원본에서 A·C 부분을 추출한 경우에도 원본 파일은 한 번 센다.
