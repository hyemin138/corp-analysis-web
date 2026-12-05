"""Validate the frozen research snapshot, not arbitrary future datasets."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from research.runtime import area_root


def validate_a(a,check,near):
    from analysis.a_company.validation.source_cells import run
    from research.reproduce import compare_frames
    from research.guards import a_cfo
    check('extracted CSVs versus final panel 252 cells', run() == 252)
    compare_frames(pd.read_csv(a/'results/financial_panel.csv'),pd.read_csv(a/'inputs/financial_panel.csv'))
    check('generated normalized panel versus adopted panel all columns', True)
    compare_frames(pd.read_csv(a/'legacy_panel/peer_panel.csv'),pd.read_csv(a/'metric_inputs/legacy_peer_panel.csv'))
    check('generated four-firm panel versus adopted legacy panel all columns', True)
    a_cfo(a)
    check('CFO labels, rounding bounds and frozen 511 KRW', True)
    panel = pd.read_csv(a/'inputs/financial_panel.csv')
    check('normalized panel 110 unique company/period/scope rows', len(panel) == 110 and not panel.duplicated(['company_id','period','scope']).any())
    check('analysis panel consolidated only', panel.scope.eq('consolidated').all())
    bridge = pd.read_csv(a/'inputs/finance_bridges.csv')
    b = bridge[(bridge.company == '태웅로직스') & (bridge.prior == 'FY24')].iloc[0]
    for key, expected in [('delta_gp',-13960488808), ('delta_bad_debt',11492156000),
                          ('delta_other_sga',13120447842), ('delta_op',-38573092650)]:
        near('FY2024→2025 '+key+' KRW', b[key], expected, atol=.01)
    near('OP identity; bad debt included once', b.delta_gp-b.delta_bad_debt-b.delta_other_sga, b.delta_op, atol=.01)
    g = pd.read_csv(a/'A_GROSS_PROFIT_DECOMPOSITION.csv')
    check('gross-profit decompositions zero residuals', g.sequential_residual.dropna().eq(0).all() and g.symmetric_residual.dropna().eq(0).all())
    med = pd.read_csv(a/'logs/financial_peer_medians.csv')
    near('six-company individual OPM-change median pp', med[med.metric.eq('delta_opm_pp')]['median'].iloc[0], -.3648047205016658)
    for period, year, typ, expected in [('FY2025',2025,'FY',30264509935), ('2025M9',2025,'M9',7903164736), ('2026M9',2026,'M9',-16167668004)]:
        # Period spelling comes from the adopted normalized panel.
        row = panel[(panel.company_id == 'taewoong') & (panel.year == year) & (panel.period_type == typ)]
        check(period+' exactly one row', len(row) == 1)
        if len(row) == 1:
            near(period+' CFO KRW', row.cfo.iloc[0], expected, atol=.01)
    cf = pd.read_csv(a/'logs/financial_cfo_bridge.csv')
    near('same 9m WC contribution KRW', cf[cf.component.str.contains('영업활동관련자산')].delta_krw.iloc[0], -46412173000, atol=.01)
    near('same 9m CFO change KRW including 511 KRW reconciliation', cf.delta_krw.sum(), -24070832740, atol=.01)


def validate_c(c,f,check,near):
    s = json.loads((c/'analysis/summary.json').read_text(encoding='utf8'))
    for key, value in [('rows',201),('development_n',151),('primary_n',192),
                       ('explanation_2026_n',41),('runs',62),('transitions',53),('observed_representative_states',9)]:
        check('regime '+key, s[key] == value)
    preds = pd.read_csv(f/'results/predictions_all.csv', parse_dates=['origin','target_date','max_train_target_date','max_interval_calibration_target'])
    check('generated prediction rows 2660', len(preds) == 2660)
    check('every training target strictly before origin', (preds.max_train_target_date < preds.origin).all())
    eligible = preds.interval80_lower.notna()
    check('interval residuals mature before origin', (preds.loc[eligible,'max_interval_calibration_target'] < preds.loc[eligible,'origin']).all())
    check('PI minimum 20', preds.loc[eligible,'interval_calibration_n'].ge(20).all())
    primary = preds[preds.actual_available & preds.target.eq('EUMED_H28') & preds.origin.ge('2025-01-01')]
    check('80 origins × 11 model specifications', len(primary) == 880 and primary.model_id.nunique() == 11 and primary.origin.nunique() == 80)
    ridge = primary[primary.model_id.eq('RIDGE')]; naive = primary[primary.model_id.eq('NAIVE')]
    near('Ridge MAE log-change points', abs(ridge.actual_y-ridge.prediction).mean(),14.349,atol=.001)
    near('Naive MAE log-change points', abs(naive.actual_y-naive.prediction).mean(),16.455,atol=.001)
    near('Ridge direction accuracy', ((ridge.actual_y>0)==(ridge.prediction>0)).mean(), .7375)
    from research.guards import window_checks
    window_checks(pd.read_csv(c/'analysis/independent_checks.csv'))
    check('C required 10 numeric and 2 invariance checks present and passed', True)


def _run(area):
    a, c, f = [area_root(x) for x in ['a_company','regime','forecast']]
    checks = []
    def check(name, passed):
        checks.append({'check':name, 'passed':bool(passed)})
    def near(name, actual, expected, atol=1e-7):
        check(name, np.isclose(actual,expected,rtol=0,atol=atol))
    if area in ['a','all']:
        validate_a(a,check,near)
    if area in ['c','all']:
        validate_c(c,f,check,near)
    repo = Path(__file__).resolve().parent.parent
    manifest = json.loads((repo/'research/SOURCE_CODE_MANIFEST.json').read_text(encoding='utf8'))
    for entry in manifest:
        if area == 'a' and '/a_company/' not in entry['destination']:
            continue
        if area == 'c' and '/c_external/' not in entry['destination']:
            continue
        check('transported file hash '+entry['destination'], hashlib.sha256((repo/entry['destination']).read_bytes()).hexdigest() == entry['destination_sha256'])
    output = {'scope':area+' frozen snapshot; author checks, not independent QA', 'status':'PASS' if all(x['passed'] for x in checks) else 'FAIL','checks':checks}
    print(output['status'],len(checks),'checks; failures:',[x['check'] for x in checks if not x['passed']])
    if output['status'] != 'PASS':
        raise SystemExit(1)
    return output


def main(area='all'):
    from research.reproduce import report_run
    with report_run(area_root('a_company').parent/('validation_'+area+'.json')) as report:
        report.update(_run(area))


if __name__ == '__main__':
    main()
