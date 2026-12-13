"""Compare the frozen private input/output set using public metadata only."""
import hashlib
import json
from contextlib import contextmanager
from pathlib import Path
import numpy as np
import pandas as pd


def specification():
    return json.loads((Path(__file__).parent/'REPRODUCTION_MANIFEST.json').read_text(encoding='utf8'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inside(root, relative):
    path = (root/relative).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError('Manifest path must stay inside supplied root')
    return path


@contextmanager
def report_run(path):
    """Replace a previous PASS before starting, including on exceptions."""
    record = {'status':'RUNNING'}

    def write():
        path.parent.mkdir(parents=True,exist_ok=True)
        temp = path.with_suffix(path.suffix+'.tmp')
        temp.write_text(json.dumps(record,indent=2),encoding='utf8')
        temp.replace(path)
    write()
    try:
        yield record
    except BaseException as error:
        record.update(status='FAIL',error=type(error).__name__+': '+str(error))
        write()
        raise
    else:
        record['status']='PASS'
        write()


def verify_inputs(work, area='c', phase='delivered'):
    if area != 'c':
        raise ValueError('This runner submits C research only')
    with report_run(work/('input_verification_'+area+'_'+phase+'.json')) as report:
        return _verify_inputs(work,area,phase,report)


def _verify_inputs(work,area,phase,report):
    from analysis.c_external.runner.guards import forecast_lock
    results = []
    lock_kind = forecast_lock(work/'forecast')
    report.update(phase=phase,lock_kind=lock_kind,results=results)
    for item in specification()['inputs']:
        if area != 'all' and item['area'] != area:
            continue
        generated = bool(item.get('generated_by'))
        if (phase == 'delivered' and generated) or (phase == 'generated' and not generated):
            continue
        if item.get('lock_only') and lock_kind != 'ORIGINAL_PAIR':
            results.append({'path':item['path'],'status':'SKIPPED_NO_ORIGINAL_LOCK'})
            continue
        p = inside(work,item['path'])
        passed = p.is_file() and digest(p) == item['sha256']
        results.append({'path':item['path'],'status':'PASS' if passed else 'MISSING_OR_CHANGED'})
    failures = [r['path'] for r in results if r['status']=='MISSING_OR_CHANGED']
    print('Input SHA checks:',sum(r['status']=='PASS' for r in results),'skips:',sum(r['status'].startswith('SKIPPED') for r in results))
    if failures:
        raise ValueError('Input snapshot mismatch: '+', '.join(failures))
    return results


def compare_frames(actual, reference, ignored_reference=(), allowed_extra=()):
    columns = [c for c in reference if c not in ignored_reference]
    if set(columns)-set(actual) or set(actual)-set(columns)-set(allowed_extra):
        raise ValueError('Unexpected missing/extra output columns')
    if len(actual) != len(reference):
        raise ValueError('Output row count changed')
    for c in columns:
        x,y = actual[c], reference[c]
        if pd.api.types.is_numeric_dtype(x) and pd.api.types.is_numeric_dtype(y):
            ax,ay = x.to_numpy(float),y.to_numpy(float)
            observed = np.isfinite(ax) & np.isfinite(ay)
            exact = observed & np.equal(ay,np.trunc(ay))
            # Reference integer-valued elements stay exact, even in a mixed fractional column.
            same = np.array_equal(ax[exact],ay[exact]) and np.allclose(ax[~exact],ay[~exact],rtol=0,atol=1e-7,equal_nan=True)
        else:
            same = x.fillna('<NA>').astype(str).equals(y.fillna('<NA>').astype(str))
        if not same:
            raise ValueError('Output column differs: '+c)


def compare(work, reference, area='c'):
    if area != 'c':
        raise ValueError('This runner submits C research only')
    with report_run(work/('comparison_'+area+'.json')) as report:
        return _compare(work,reference,area,report)


def _compare(work,reference,area,report):
    results = []
    report['results']=results
    for item in specification()['comparisons']:
        if area != 'all' and item['area'] != area:
            continue
        a = inside(work,item['output']); b = inside(reference,item['output'])
        if not b.is_file() or digest(b) != item['reference_sha256']:
            raise ValueError('Missing/changed reference: '+item['output'])
        compare_frames(pd.read_csv(a),pd.read_csv(b),item['ignored_reference_columns'],item['allowed_extra_columns'])
        results.append({'output':item['output'],'status':'PASS','byte_equal':digest(a)==digest(b)})
    print('CSV comparison:',len(results),'passed;',sum(r['byte_equal'] for r in results),'byte identical')
    return results
