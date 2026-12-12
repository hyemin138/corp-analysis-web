"""Connect the frozen input transformations without the discarded cluster search."""
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root
from preprocessing.c_external import weekly, market_inputs, native

# Final adopted qualification union, not selected again on new data.
BASE = ['log_kcci', 'change_4_release', 'volatility_8_release',
        'europe_relative', 'route_dispersion']
FLOW = ['cape_suez_log_ratio', 'panama_change_4_release']
WEEKLY = ['scfi_logchg1', 'ccfi_std8']


def main():
    root = area_root('regime'); inputs = root/'inputs'
    k, d, _ = market_inputs.audit_inputs(inputs)
    f, _ = market_inputs.build_features(k, d)
    f['common_sample'] = f.split.ne('warmup_2022') & f[BASE+FLOW].notna().all(axis=1)
    f['missing_reason'] = ['2022_warmup_not_fitted' if row.split == 'warmup_2022'
                           else 'missing:'+','.join(c for c in BASE+FLOW if pd.isna(row[c]))
                           if not row.common_sample else '' for _, row in f.iterrows()]
    raw = weekly.parse_raw()
    n = weekly.native_features(raw)
    aligned = weekly.align(n, f)
    aligned['legacy_common_sample'] = aligned.common_sample
    aligned['common_sample'] &= aligned[BASE+FLOW+WEEKLY].notna().all(axis=1)
    aligned, _ = weekly.divergence(aligned, aligned.common_sample & aligned.split.eq('development'))
    weekly.save('joined_features.csv', aligned)
    # Native calendar/observation windows used by final v4.1 explanation.
    series = pd.concat([k[['date','KCCI']].rename(columns={'KCCI':'value'}).assign(series='KCCI'),
                        raw[['observed_date','index_points','series']].rename(
                            columns={'observed_date':'date','index_points':'value'})], ignore_index=True)
    weekly.save('native_time_series.csv', native.native_features(series))
    weekly.save('weekly_indices.csv', raw)
    assert len(k) == 201 and len(d) == 7064
    assert aligned.common_sample.sum() == 192
    print('KCCI 201; weekly 395 + 395; PortWatch 7064; complete dates 192')
