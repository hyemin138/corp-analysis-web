"""기존 A 연구 단위 테스트를 실행한다.

입력: data/a_legacy/tests / 출력: A/logs.
주의: 원래 테스트 파일은 팀 공유 ZIP에 없다."""
from pathlib import Path
import unittest,sys,io,json,platform
R=Path(__file__).resolve().parents[2]/'data'/'a_legacy';LOG=R/'A/logs';LOG.mkdir(parents=True,exist_ok=True)
suite=unittest.defaultTestLoader.discover(str(R/'tests'),pattern='test_a_*.py')
if suite.countTestCases() == 0:
    raise SystemExit('원본 테스트 파일이 없어 검증을 실행할 수 없습니다.')
stream=io.StringIO();result=unittest.TextTestRunner(stream=stream,verbosity=2).run(suite)
text=stream.getvalue();(LOG/'test_run.txt').write_text(text,encoding='utf-8')
counts=json.loads((LOG/'validation.json').read_text(encoding='utf-8')).get('counts',{}) if (LOG/'validation.json').is_file() else {}
report=dict(status='PASS' if result.wasSuccessful() else 'FAIL',tests_run=result.testsRun,failures=len(result.failures),errors=len(result.errors),skipped=len(result.skipped),python=platform.python_version(),counts=counts,log='A/logs/test_run.txt',reproduction='A/logs/reproduction.json')
(LOG/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=True));sys.exit(0 if result.wasSuccessful() else 1)
