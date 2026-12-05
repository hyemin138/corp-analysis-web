"""연구자료 없이 판본 거부·외부 인용·원본 덮어쓰기 방지를 검사한다."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from prototype import build_submission as builder

class SubmissionGuards(unittest.TestCase):
    def test_external_citations_and_json_are_unchanged(self):
        for value in ['외부문헌 pp. 120-135', '{"cite":"pp. 120-135"}', '일반 문서 p.10']:
            self.assertEqual(builder.page_references(value), value)

    def test_report_citation_and_total_have_distinct_mapping(self):
        self.assertEqual(builder.page_references('BOOST 최종 보고서 p.14, 총 29쪽'),
                         'BOOST 최종 보고서 p.15, 총 31쪽')

    def test_unapproved_pair_is_rejected_without_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);source=root/'source.html';pdf=root/'input.pdf';out=root/'output'
            source.write_text('<html>검사 전용</html>',encoding='utf8');pdf.write_bytes(b'not-a-pdf')
            with self.assertRaisesRegex(ValueError,'승인된'):
                builder.build(source,pdf,out)
            self.assertFalse(out.exists())

    def test_all_output_paths_protect_input_bytes(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp);out=root/'output';folder=out/'03_개별대시보드';folder.mkdir(parents=True)
            pdf=root/'input.pdf';pdf.write_bytes(b'guard fixture PDF')
            sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
            paths=[out/'02_ABCD_통합브리핑보드.html']+[folder/f'{area}_dashboard.html' for area in 'ABC']+[out.with_name(out.name+'_build_audit.json')]
            for source in paths:
                source.write_bytes(b'guard fixture')
                with patch.object(builder,'SOURCE_SHA256',sha(source)),patch.object(builder,'V3_SHA256',sha(pdf)):
                    with self.assertRaisesRegex(ValueError,'모든 출력'):
                        builder.build(source,pdf,out)
                self.assertEqual(source.read_bytes(),b'guard fixture')

if __name__=='__main__':
    unittest.main()
