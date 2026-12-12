"""Offline stage runner. Invoke from repository root; inputs never collected here."""
import argparse
import importlib
import os
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage', choices=['c-preprocess', 'c-regime', 'c-features',
                                    'c-fit', 'c-evaluate', 'validate', 'verify-inputs', 'compare'])
    p.add_argument('--work-dir', default='_local/work', type=Path)
    p.add_argument('--area', choices=['c'], default='c')
    p.add_argument('--reference-dir', type=Path, default=Path('_local/reference'))
    p.add_argument('--phase', choices=['delivered','generated','all'], default='delivered')
    args = p.parse_args()
    if not __debug__:
        raise RuntimeError('Do not use -O: preserved source calculations contain assertions')
    os.environ['TAEWOONG_WORKDIR'] = str(args.work_dir.resolve())
    from analysis.c_external.runner.runtime import prepare
    for area in ['regime', 'forecast']:
        prepare(area)
    if args.stage == 'c-preprocess':
        from preprocessing.c_external.pipeline import main as preprocess
        preprocess()
    elif args.stage == 'c-regime':
        from analysis.c_external.regime.engine import analyze
        from analysis.c_external.runner.runtime import area_root
        analyze(area_root('regime'))
    elif args.stage == 'validate':
        from analysis.c_external.runner.validate import main as validate
        validate(args.area)
    elif args.stage in ['verify-inputs', 'compare']:
        from analysis.c_external.runner.reproduce import verify_inputs, compare
        if args.stage == 'verify-inputs':
            verify_inputs(args.work_dir.resolve(), args.area, args.phase)
        else:
            compare(args.work_dir.resolve(), args.reference_dir.resolve(), args.area)
    else:
        from analysis.c_external.runner.runtime import area_root
        from analysis.c_external.runner.guards import forecast_inputs, forecast_features, forecast_lock
        forecast_inputs(area_root('forecast'))
        if args.stage == 'c-fit':
            forecast_lock(area_root('forecast'))
            forecast_features(area_root('forecast'))
        module = {'c-features': 'forecast_data', 'c-fit': 'forecast_models',
                  'c-evaluate': 'analyze_forecasts'}[args.stage]
        importlib.import_module('analysis.c_external.forecast.'+module).main()
        if args.stage == 'c-evaluate':
            from analysis.c_external.forecast.asof_fixed_train import main as asof
            asof()


if __name__ == '__main__':
    main()
