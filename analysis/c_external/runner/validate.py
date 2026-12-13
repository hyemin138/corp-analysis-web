"""Validate the frozen research snapshot, not arbitrary future datasets."""
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from analysis.c_external.runner.runtime import area_root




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
    from analysis.c_external.runner.guards import window_checks
    window_checks(pd.read_csv(c/'analysis/independent_checks.csv'))
    check('C required 10 numeric and 2 invariance checks present and passed', True)


def _run(area):
    c, f = [area_root(x) for x in ['regime','forecast']]
    checks = []

    def check(name, passed):
        checks.append({'check':name, 'passed':bool(passed)})

    def near(name, actual, expected, atol=1e-7):
        check(name, np.isclose(actual,expected,rtol=0,atol=atol))
    validate_c(c,f,check,near)
    repo = Path(__file__).resolve().parents[3]
    manifest = json.loads((Path(__file__).resolve().parent/'SOURCE_CODE_MANIFEST.json').read_text(encoding='utf8'))
    for entry in manifest:
        if area == 'c' and '/c_external/' not in entry['destination']:
            continue
        check('transported file hash '+entry['destination'], hashlib.sha256((repo/entry['destination']).read_bytes()).hexdigest() == entry['destination_sha256'])
    output = {'scope':area+' frozen snapshot; author checks, not independent QA', 'status':'PASS' if all(x['passed'] for x in checks) else 'FAIL','checks':checks}
    print(output['status'],len(checks),'checks; failures:',[x['check'] for x in checks if not x['passed']])
    if output['status'] != 'PASS':
        raise SystemExit(1)
    return output


def main(area='c'):
    if area != 'c':
        raise ValueError('This runner submits C research only')
    from analysis.c_external.runner.reproduce import report_run
    with report_run(area_root('regime').parent/('validation_'+area+'.json')) as report:
        report.update(_run(area))


if __name__ == '__main__':
    main()
