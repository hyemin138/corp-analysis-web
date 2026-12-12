"""Authorize only the documented source-to-package code transport in a copied lock."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work-dir', type=Path, default=Path('_local/work'))
    args = p.parse_args()
    repo = Path(__file__).resolve().parents[3]
    entries = json.loads((Path(__file__).resolve().parent/'SOURCE_CODE_MANIFEST.json').read_text(encoding='utf8'))
    entry = next(x for x in entries if x['destination'].endswith('/forecast_models.py'))
    digest = hashlib.sha256((repo/entry['destination']).read_bytes()).hexdigest()
    if digest != entry['destination_sha256']:
        raise ValueError('Transported module differs from reviewed manifest')
    audit = args.work_dir/'forecast/audit'
    correction = json.loads((audit/'implementation_amendment.json').read_text(encoding='utf8'))
    lock = json.loads((audit/'design_lock.json').read_text(encoding='utf8'))
    if correction['old_code_hash'] != lock['code_hash'] or correction['new_code_hash'] != entry['source_sha256']:
        raise ValueError('Original R1 lock/source chain does not match')
    (audit/'port_amendment.json').write_text(json.dumps({
        'source_code_sha256': entry['source_sha256'], 'transported_code_sha256': digest,
        'reason': 'Portable imports and output root only; original R1 calculations retained'
    }, indent=2), encoding='utf8')


if __name__ == '__main__':
    main()
