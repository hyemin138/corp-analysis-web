"""Apply the adopted newest-filed comparator policy to cached DART reports."""
import csv
import json
from research.runtime import area_root
from research.a_company.preprocessing.dart import extract


def main():
    root = area_root('a_company')
    reports = json.loads((root/'metric_inputs/dart_reports.json').read_text(encoding='utf-8'))
    chosen = {}; evidence = {}
    for item in sorted(reports, key=lambda x: x['report']['rcp']):
        scope = item['scope']
        if scope not in ['consolidated', 'separate']:
            raise ValueError('Explicit accounting scope required')
        path = (root/item['path']).resolve()
        if not path.is_relative_to((root/'sources').resolve()):
            raise ValueError('Cached source must be inside workspace sources')
        rows, cells = extract(path, item['report'], item['company_id'], item['company'], scope)
        for row in rows:
            key = (row['company_id'], scope, row['year'])
            chosen[key] = row
            evidence[key] = [c for c in cells if c['year'] == row['year']]
    for filename, rows in [('dart_extracted.csv', list(chosen.values())),
                           ('dart_cells.csv', [r for group in evidence.values() for r in group])]:
        keys = list(dict.fromkeys(k for row in rows for k in row))
        with (root/'results'/filename).open('w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, keys); w.writeheader(); w.writerows(rows)
    print('Offline extracted company/scope/year rows:', len(chosen))
