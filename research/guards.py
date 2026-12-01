"""Reject invalid inputs around the preserved calculation functions."""
import numpy as np
import pandas as pd


def unique(frame, columns):
    if frame[columns].isna().any().any() or frame.duplicated(columns).any():
        raise ValueError('Missing or duplicate input key: '+','.join(columns))


def positive(frame, columns):
    values = frame[columns].to_numpy(dtype=float)
    if not np.isfinite(values).all() or not (values > 0).all():
        raise ValueError('Nonpositive or nonfinite input: '+','.join(columns))


def accounting(frame):
    unique(frame, ['company_id','period_type','year'])
    signed = frame.cogs_sign_convention.astype(str).str.contains('signed expense', regex=False)
    allowed = frame.cogs_sign_convention.isin([
        'reported signed expense (negative); revenue + cogs = GP',
        'reported positive cost; revenue - cogs = GP'])
    if not allowed.all():
        raise ValueError('Unknown cogs_sign_convention; retain adopted literal values')
    expense = frame.cogs.where(~signed, -frame.cogs)
    observed = frame[['revenue','cogs','gp']].notna().all(axis=1)
    if not np.isclose(frame.loc[observed,'revenue']-expense[observed], frame.loc[observed,'gp'], rtol=0, atol=1).all():
        raise ValueError('Revenue minus normalized COGS differs from GP by >1 KRW')


def a_metrics(module):
    eligible = set(module.peer_table().query('analysis_included').company_id)
    fy = module.read('financial_panel.csv')
    fy = fy[fy.company_id.isin(eligible) & fy.scope.eq('consolidated')].copy()
    fy['period_type'] = 'FY'
    m9 = module.read('legacy_peer_panel.csv')
    m9 = m9[m9.period_type.eq('M9')].copy()
    if not m9.scope.eq('consolidated').all() or not m9.company_id.isin(eligible).all():
        raise ValueError('M9 rows must be consolidated and selected A companies')
    # The original M9 contract uses positive expenses; the adopted FY file has literals.
    if 'cogs_sign_convention' not in m9:
        m9['cogs_sign_convention'] = 'reported positive cost; revenue - cogs = GP'
    else:
        m9['cogs_sign_convention'] = m9.cogs_sign_convention.fillna('reported positive cost; revenue - cogs = GP')
    accounting(pd.concat([fy,m9],ignore_index=True))


def a_cfo(root):
    rows = pd.read_csv(root/'logs/financial_cfo_source_rows.csv')
    note = rows[rows.file.eq('finance_taewoong_q3_notes.html')]
    face = rows[rows.file.eq('finance_taewoong_q3_cfs.html')]
    keys = ['당기순이익','조정항목','영업활동관련자산']
    parts = []
    for row_id, key in zip([1,2,32],keys):
        row = note[note.row.eq(row_id)]
        if len(row) != 1 or key not in row.account.iloc[0]:
            raise ValueError('CFO note row/label mapping differs from frozen source')
        parts.append(row.iloc[0])
    generated = note[note.account.str.contains('영업으로부터')]
    if len(generated) != 1:
        raise ValueError('Ambiguous generated-cash subtotal')
    for col in ['current_krw','prior_krw']:
        if abs(sum(int(r[col]) for r in parts)-int(generated.iloc[0][col])) > 2000:
            raise ValueError('Net income/adjustment/WC note difference exceeds rounding bound 2000 KRW')
        if abs(int(face.iloc[1][col])-int(generated.iloc[0][col])) > 2000:
            raise ValueError('CFO note-to-face difference exceeds rounding bound 2000 KRW')
    residual = int(face.iloc[1].delta_krw)-sum(int(r.delta_krw) for r in parts)
    if residual != 511:
        raise ValueError('Frozen CFO rounding delta must be 511 KRW, not an error plug')


def a_annotations(root):
    from research.a_company.analysis.decompose import read, save
    name = 'A_BAD_DEBT_WORKING_CAPITAL.csv'
    rows = read(root/name)
    for row in rows:
        row['additivity'] = 'OVERLAPPING_TOTALS_AND_CHILDREN_DO_NOT_SUM; use financial_cfo_bridge for additive delta'
    save(name, rows)


def forecast_inputs(root):
    routes = pd.read_csv(root/'inputs/routes.csv',parse_dates=['date'])
    unique(routes,['date']); positive(routes,['KCCI','KNEI','KMDI'])
    weekly = pd.read_csv(root/'inputs/weekly_indices.csv',parse_dates=['observed_date'])
    unique(weekly,['series','observed_date']); positive(weekly,['index_points'])
    if set(weekly.series) != {'SCFI','CCFI'}:
        raise ValueError('SCFI and CCFI are required')
    # Optional state-stage input: forecast can run alone, but co-located inputs must agree.
    regime = root.parent/'regime/inputs'
    canonical = regime/'kcci_canonical.csv'
    if canonical.exists():
        other = pd.read_csv(canonical,parse_dates=['date'])
        pd.testing.assert_frame_equal(routes[['date','KCCI','KNEI','KMDI']].reset_index(drop=True),
                                      other[['date','KCCI','KNEI','KMDI']].reset_index(drop=True),check_dtype=False)
    other_weekly = regime/'weekly_indices.csv'
    if other_weekly.exists():
        other = pd.read_csv(other_weekly,parse_dates=['observed_date'])
        columns = ['series','observed_date','index_points','provider_registration_date']
        pd.testing.assert_frame_equal(weekly[columns].sort_values(columns[:2]).reset_index(drop=True),
                                      other[columns].sort_values(columns[:2]).reset_index(drop=True),check_dtype=False)


def forecast_features(root):
    from research.c_market.forecast.forecast_data import FEATURES
    f = pd.read_csv(root/'inputs/forecast_features.csv',parse_dates=['date'])
    unique(f,['date'])
    cols = sorted(set(sum(FEATURES.values(),[])))
    if not np.isfinite(f.loc[f.features_complete,cols].to_numpy(float)).all():
        raise ValueError('Complete forecast feature rows contain nonfinite values')
