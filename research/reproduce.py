"""Compare the frozen private input/output set using public metadata only."""
import hashlib
import json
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


def verify_inputs(work, area='all'):
    results = []
    frozen_lock = (work/'forecast/audit/design_lock.json').exists()
    for item in specification()['inputs']:
        if area != 'all' and item['area'] != area:
            continue
        if item.get('lock_only') and not frozen_lock:
            results.append({'path':item['path'],'status':'SKIPPED_NO_ORIGINAL_LOCK'})
            continue
        p = inside(work,item['path'])
        passed = p.is_file() and digest(p) == item['sha256']
        results.append({'path':item['path'],'status':'PASS' if passed else 'MISSING_OR_CHANGED'})
    (work/('input_verification_'+area+'.json')).write_text(json.dumps(results,indent=2),encoding='utf8')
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
            integral = np.equal(ax[observed],np.trunc(ax[observed])).all() and np.equal(ay[observed],np.trunc(ay[observed])).all()
            if integral:
                # KRW columns can be float-typed because NA exists; never tolerate a won error.
                same = np.array_equal(ax,ay,equal_nan=True)
            else:
                same = np.allclose(ax,ay,rtol=1e-12,atol=1e-9,equal_nan=True)
        else:
            same = x.fillna('<NA>').astype(str).equals(y.fillna('<NA>').astype(str))
        if not same:
            raise ValueError('Output column differs: '+c)


def compare(work, reference, area='all'):
    results = []
    for item in specification()['comparisons']:
        if area != 'all' and item['area'] != area:
            continue
        a = inside(work,item['output']); b = inside(reference,item['output'])
        if not b.is_file() or digest(b) != item['reference_sha256']:
            raise ValueError('Missing/changed reference: '+item['output'])
        compare_frames(pd.read_csv(a),pd.read_csv(b),item['ignored_reference_columns'],item['allowed_extra_columns'])
        results.append({'output':item['output'],'status':'PASS','byte_equal':digest(a)==digest(b)})
    (work/('comparison_'+area+'.json')).write_text(json.dumps(results,indent=2),encoding='utf8')
    print('CSV comparison:',len(results),'passed;',sum(r['byte_equal'] for r in results),'byte identical')
    return results
