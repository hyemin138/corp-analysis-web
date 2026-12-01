"""Public package boundary/security checks; no private input traversal."""
import ast
import json
import re
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    failures = []
    files = [p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    forbidden_suffixes = {'.csv','.xls','.xlsx','.parquet','.pkl','.pickle','.joblib','.zip','.html'}
    forbidden_names = ('abc_', 'bc_', 'margin_corr_', 'volatility_outlier_sensitivity')
    for p in files:
        relative = str(p.relative_to(root))
        if p.suffix in forbidden_suffixes or (p.suffix == '.json' and p.name != 'SOURCE_CODE_MANIFEST.json'):
            failures.append(relative+': raw data/output extension')
        if p.name.lower().startswith(forbidden_names):
            failures.append(relative+': excluded research file')
        if p.suffix not in {'.py','.md','.txt','.json'}:
            continue
        text = p.read_text(encoding='utf-8-sig')
        sensitive = r'[A-Za-z]:[/\\]Users[/\\]|' + '/' + r'home/[^/]+/|github_pat_[A-Za-z0-9_]{25,}|gh[pousr]_[A-Za-z0-9]{30,}'
        if re.search(sensitive, text):
            failures.append(relative+': personal path or credential token')
        if p.suffix == '.py':
            ast.parse(text)
            if p.name != 'check_package.py' and re.search(r'CrossAnalysisProvider|abc_quarterly_cross|bc_monthly_cross|margin_corr_', text):
                failures.append(relative+': excluded implementation reference')
    print(json.dumps({'files':len(files),'failures':failures},ensure_ascii=False))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
