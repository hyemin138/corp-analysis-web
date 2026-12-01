"""Offline stage runner. Invoke from repository root; inputs never collected here."""
import argparse
import importlib
import os
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=['a-dart', 'a-legacy', 'a-preprocess', 'a-metrics', 'a-analyze',
                                    'c-preprocess', 'c-regime', 'c-features',
                                    'c-fit', 'c-evaluate', 'validate'])
    p.add_argument('--work-dir', default='_local/work', type=Path)
    args = p.parse_args()
    os.environ['TAEWOONG_WORKDIR'] = str(args.work_dir.resolve())
    from research.runtime import prepare
    for area in ['a_company', 'regime', 'forecast']:
        prepare(area)
    if args.stage == 'a-dart':
        from research.a_company.preprocessing.reports import main as extract
        extract()
    elif args.stage == 'a-legacy':
        from research.a_company.preprocessing.legacy_panel import build
        build()
    elif args.stage == 'a-preprocess':
        from research.a_company.preprocessing import statements as s
        data = s.financials()
        s.bridges(data); s.segments(data); s.expenses(); s.cash_and_ar(); s.check(data)
    elif args.stage == 'a-metrics':
        from research.a_company.preprocessing import metrics as m
        data = m.build_metrics()
        m.save(m.ROOT/'results/financial_panel.csv', data)
        m.save(m.ROOT/'results/financial_bridges.csv', m.bridges(data))
    elif args.stage == 'a-analyze':
        from research.a_company.analysis import decompose, financial_extra, peer_notes
        from research.a_company.validation import financial_validate
        decompose.main(); financial_extra.run(); peer_notes.run(); financial_validate.run()
    elif args.stage == 'c-preprocess':
        from research.c_market.preprocessing.pipeline import main as preprocess
        preprocess()
    elif args.stage == 'c-regime':
        from research.c_market.regime.engine import analyze
        from research.runtime import area_root
        analyze(area_root('regime'))
    elif args.stage == 'validate':
        from research.validate import main as validate
        validate()
    else:
        module = {'c-features': 'forecast_data', 'c-fit': 'forecast_models',
                  'c-evaluate': 'analyze_forecasts'}[args.stage]
        importlib.import_module('research.c_market.forecast.'+module).main()
        if args.stage == 'c-evaluate':
            from research.c_market.forecast.asof_fixed_train import main as asof
            asof()


if __name__ == '__main__':
    main()
