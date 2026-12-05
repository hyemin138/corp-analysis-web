"""Public package boundary/security checks; no private input traversal."""
import ast
import json
import re
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent
    failures = []
    files = [p for p in root.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    for relative in ['preprocessing/a_company','preprocessing/c_external','analysis/a_company','analysis/c_external']:
        files += [p for p in (root.parent/relative).rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    files += [root.parent/'prototype/build_submission.py',root.parent/'prototype/requirements.txt',root.parent/'prototype/test_submission.py']
    files += [root.parent/name for name in ['.env.example','.gitignore','.gitattributes','README.md'] if (root.parent/name).is_file()]
    forbidden_suffixes = {'.csv','.xls','.xlsx','.parquet','.pkl','.pickle','.joblib','.zip','.html','.pdf'}
    forbidden_names = ('abc_', 'bc_', 'margin_corr_', 'volatility_outlier_sensitivity')
    for p in files:
        relative = str(p.relative_to(root.parent))
        if p.suffix in forbidden_suffixes or (p.suffix == '.json' and p.name not in ['SOURCE_CODE_MANIFEST.json','REPRODUCTION_MANIFEST.json']):
            failures.append(relative+': raw data/output extension')
        if p.name.lower().startswith(forbidden_names):
            failures.append(relative+': excluded research file')
        if p.suffix not in {'.py','.md','.txt','.json'}:
            continue
        text = p.read_text(encoding='utf-8-sig')
        if re.search(r'[A-Za-z0-9+/]{500,}={0,2}',text):
            failures.append(relative+': unexpected long encoded payload')
        sensitive = r'[A-Za-z]:[/\\]Users[/\\]|' + '/' + r'home/[^/]+/|' + '/' + r'Users/[^/]+/|github_pat_[A-Za-z0-9_]{25,}|gh[pousr]_[A-Za-z0-9]{30,}'
        if re.search(sensitive, text):
            failures.append(relative+': personal path or credential token')
        if p.suffix == '.py':
            ast.parse(text)
            if p.name != 'check_package.py' and re.search(r'CrossAnalysisProvider|abc_quarterly_cross|bc_monthly_cross|margin_corr_', text):
                failures.append(relative+': excluded implementation reference')
        if p.name == 'REPRODUCTION_MANIFEST.json':
            meta = json.loads(text)
            if meta.get('schema') != 'research-reproduction-metadata-v1':
                failures.append(relative+': unexpected metadata schema')
            for entry in meta['inputs']:
                if set(entry) != {'area','path','bytes','sha256','lock_only','generated_by'} or not re.fullmatch('[0-9a-f]{64}',entry['sha256']):
                    failures.append(relative+': input metadata keys/digest invalid')
            for entry in meta['comparisons']:
                if set(entry) != {'area','output','reference_source','reference_sha256','rows','ignored_reference_columns','allowed_extra_columns'} or not re.fullmatch('[0-9a-f]{64}',entry['reference_sha256']):
                    failures.append(relative+': comparison metadata keys/digest invalid')
    print(json.dumps({'files':len(files),'failures':failures},ensure_ascii=False))
    if failures:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
