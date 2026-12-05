"""Compare extracted CSVs (42 FY rows × six accounts) to the final panel."""
import json
import pandas as pd
from research.runtime import area_root


def run():
    root = area_root('a_company')
    final = pd.read_csv(root/'inputs/financial_panel.csv')
    legacy = pd.read_csv(root/'legacy_panel/peer_panel.csv')
    new = pd.read_csv(root/'results/dart_extracted.csv')
    raw = pd.concat([legacy[legacy.period_type.eq('FY')], new], ignore_index=True)
    expected_keys = {(company, year, 'consolidated') for company in
                     ['taewoong','hansol','intergis','kctc','hanjin','hanex','cj']
                     for year in range(2020,2026)}
    keys = list(zip(raw.company_id,raw.year,raw.scope))
    if len(keys) != len(set(keys)) or set(keys) != expected_keys:
        raise ValueError('Source comparison requires each of the frozen 42 consolidated FY keys exactly once')
    checks = []
    for r in raw.to_dict('records'):
        expected = final[(final.company_id == r['company_id']) & (final.year == r['year']) &
                         final.period_type.eq('FY') & (final.scope == r['scope'])]
        if len(expected) != 1:
            raise ValueError('Ambiguous or missing final company/scope/year')
        for col in ['revenue','cogs','gp','sga_face','op','cfo']:
            checks.append({'company_id':r['company_id'], 'year':r['year'], 'scope':r['scope'],
                           'metric':col, 'passed':int(r[col]) == int(expected.iloc[0][col])})
    (root/'logs/source_cell_validation.json').write_text(json.dumps(checks,indent=2),encoding='utf8')
    if len(checks) != 252 or not all(c['passed'] for c in checks):
        raise ValueError('Frozen 252-cell source comparison failed')
    return len(checks)
