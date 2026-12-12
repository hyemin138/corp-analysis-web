"""
C 전처리 실행 순서 연결: 원자료 대사 → KCCI·통항 특징 → SCFI·CCFI 정렬 → 저장
- 실행: 저장소 루트에서 python -m analysis.c_external.runner.run c-preprocess
- 입력: _local/work/regime/inputs/ (kcci_original.xls, kcci_canonical.csv, portwatch_canonical.csv,
        portwatch_raw_records.csv, raw/의 SCFI·CCFI XLS 3개)
- 결과: 같은 폴더의 joined_features.csv, native_time_series.csv, weekly_indices.csv 등
- 주의: 확정된 연구 스냅숏 재현용 (폐기된 군집 탐색은 포함하지 않음), 개수 확인 assert로 입력 변경 시 중단
"""
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root
from preprocessing.c_external import weekly, market_inputs, native

# ============================ [설정] ============================
# 최종 채택된 특징 묶음 (새 데이터로 다시 고르지 않음)
BASE = ['log_kcci', 'change_4_release', 'volatility_8_release',
        'europe_relative', 'route_dispersion']                   # KCCI 운임 특징
FLOW = ['cape_suez_log_ratio', 'panama_change_4_release']        # 통항 특징
WEEKLY = ['scfi_logchg1', 'ccfi_std8']                           # SCFI·CCFI 특징
# ===============================================================


def main():
    """C 전처리 전체 실행과 결과 저장, 결과 개수 확인"""
    # 1. KCCI·PortWatch 원자료 대사와 KCCI·통항 특징
    root = area_root('regime')
    inputs = root/'inputs'
    k, d, _ = market_inputs.audit_inputs(inputs)
    f, _ = market_inputs.build_features(k, d)

    # 2. 완전입력 표본 표시와 결측 사유
    f['common_sample'] = f.split.ne('warmup_2022') & f[BASE+FLOW].notna().all(axis=1)
    f['missing_reason'] = ['2022_warmup_not_fitted' if row.split == 'warmup_2022'
                           else 'missing:'+','.join(c for c in BASE+FLOW if pd.isna(row[c]))
                           if not row.common_sample else '' for _, row in f.iterrows()]

    # 3. SCFI·CCFI 원 XLS 정제와 KCCI 날짜 정렬, 개발기간 기준 괴리 지표
    raw = weekly.parse_raw()
    n = weekly.native_features(raw)
    aligned = weekly.align(n, f)
    aligned['legacy_common_sample'] = aligned.common_sample
    aligned['common_sample'] &= aligned[BASE+FLOW+WEEKLY].notna().all(axis=1)
    aligned, _ = weekly.divergence(aligned, aligned.common_sample & aligned.split.eq('development'))
    weekly.save('joined_features.csv', aligned)

    # 4. 최종 v4.1 설명에 쓰는 지수별 관측·달력 창 특징
    series = pd.concat([k[['date','KCCI']].rename(columns={'KCCI':'value'}).assign(series='KCCI'),
                        raw[['observed_date','index_points','series']].rename(
                            columns={'observed_date':'date','index_points':'value'})], ignore_index=True)
    weekly.save('native_time_series.csv', native.native_features(series))
    weekly.save('weekly_indices.csv', raw)

    # 5. 스냅숏 개수 확인 (KCCI 201개, PortWatch 7,064행, 완전입력 192개)
    assert len(k) == 201 and len(d) == 7064
    assert aligned.common_sample.sum() == 192
    print('KCCI 201; weekly 395 + 395; PortWatch 7064; complete dates 192')
