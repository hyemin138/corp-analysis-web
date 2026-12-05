"""비공개 통합 HTML과 승인된 PDF를 받아 로컬 제출본을 만든다. 데이터는 업로드하지 않는다."""
import argparse
import base64
import hashlib
import io
import json
import re
from pathlib import Path

SOURCE_SHA256 = 'a3f69d026d585fe2c429ad5e1df80e9d711eb417287af0ccc45db049244292cd'
OLD_PDF_SHA256 = '3760ff321b433120062526a8075450dda22cf6b246aa6f67cabf2c6433386f5f'
V3_SHA256 = '68fb2aa7ecd85ca8243231dd041a8cde0021019bbd81f39d07435eb25a712f86'


def page_references(text):
    # 29쪽 판본과 v3 본문·표·그림을 대조한 대응: 기존 6~29쪽은 v3 7~30쪽.
    continuations = [' · 12쪽 B 고객산업, 15~16쪽 종합, 25쪽 결론',
                     ' · 2026.12, 17~23쪽 및 29쪽.',
                     ' (가정·목표·실행 일정은 팀 제안). 검증 기록 p.7 및 p.28.']
    if text.strip().startswith('· 2026.12, 총 29쪽 · A 분석'):
        continuations.append(text)
    if not ('BOOST' in text or '보고서' in text or text in continuations):
        return text
    def shift(match):
        return re.sub(r'\d+', lambda n: str(int(n[0]) + (6 <= int(n[0]) <= 29)), match[0])
    text = re.sub(r'(?<![\w])pp?\.\s*\d+(?:\s*[~～·,–−-]\s*\d+)*', shift, text)
    text = re.sub(r'(?<!\d)\d+(?:[~～·]\d+)*쪽', shift, text)
    text = text.replace('총 30쪽','총 31쪽').replace('2026.12, 30쪽','2026.12, 31쪽')
    return text


def build(source, pdf, output, b_html=None):
    from bs4 import BeautifulSoup
    from pypdf import PdfReader
    digest=lambda data: hashlib.sha256(data).hexdigest()
    if digest(source.read_bytes()) != SOURCE_SHA256 or digest(pdf.read_bytes()) != V3_SHA256:
        raise ValueError('승인된 29쪽 내장 원본 HTML·v3 PDF 쌍만 입력하세요. 변환된 HTML 재입력은 금지합니다.')
    targets=[output/'02_ABCD_통합브리핑보드.html']+[output/'03_개별대시보드'/f'{area}_dashboard.html' for area in ['A','B','C']]
    receipt=output.with_name(output.name+'_build_audit.json')
    if any(p.resolve()==t.resolve() for p in [source,pdf]+([b_html] if b_html else []) for t in targets+[receipt]):
        raise ValueError('입력 원본과 모든 출력 경로를 분리하세요.')
    if len(PdfReader(pdf).pages) != 31:
        raise ValueError('최종 v3 31쪽 PDF가 필요합니다.')
    original = source.read_text(encoding='utf-8-sig')
    soup = BeautifulSoup(original, 'html.parser')
    old_pdf = soup.find('script', id='tgl-research-pdf')
    if old_pdf is None:
        raise ValueError('기존 PDF 내장 영역이 없습니다.')
    old_bytes=base64.b64decode(old_pdf.string,validate=True)
    if digest(old_bytes)!=OLD_PDF_SHA256 or len(PdfReader(io.BytesIO(old_bytes)).pages)!=29:
        raise ValueError('기존 내장 PDF 판본이 다릅니다.')
    for area in 'ABCD':
        if not all(soup.find(id=prefix+area) for prefix in ['tgl-page-','tgl-style-','tgl-code-']):
            raise ValueError('기존 영역별 템플릿·진입점이 없습니다: '+area)
    if sum("const keys=['A','B','C','D']" in (script.string or '') for script in soup.find_all('script'))!=1:
        raise ValueError('검토한 공통 라우터가 없습니다.')
    old_pdf.string = base64.b64encode(pdf.read_bytes()).decode('ascii')
    changes = []
    for node in list(soup.find_all(string=True)):
        if node.parent.name=='style' or (node.parent.name=='script' and node.parent.get('id') not in ['tgl-code-B','tgl-code-C']):
            continue
        value = str(node)
        if node.parent.name=='script':
            revised=re.sub(r'BOOST 최종 보고서[^`"\n]*',lambda m:page_references(m[0]),value)
        else:
            revised=page_references(value)
        if revised != value:
            if node.parent.name=='script':
                before=re.findall(r'BOOST 최종 보고서[^`"\n]*',value)
                after=re.findall(r'BOOST 최종 보고서[^`"\n]*',revised)
                changes.extend({'script':node.parent.get('id'),'before':x,'after':y} for x,y in zip(before,after) if x!=y)
            else:
                changes.append({'before':value,'after':revised})
            node.replace_with(revised)
    for a in soup.select('[data-tgl-report="download"]'):
        a['download'] = '태웅로직스_기말연구보고서_BOOST_최종_v3.pdf'
    output.mkdir(parents=True, exist_ok=True)
    combined = output/'02_ABCD_통합브리핑보드.html'
    combined.write_text(str(soup), encoding='utf8')
    written=[combined]
    separate=output/'03_개별대시보드'; separate.mkdir(exist_ok=True)
    # 기존 영역별 템플릿·격리된 실행 진입점과 공통 라우터를 재사용한다.
    for area in ['A','C']:
        single=BeautifulSoup(str(soup), 'html.parser')
        for other in set('ABCD')-{area}:
            for key in ['tgl-page-','tgl-style-','tgl-code-']:
                el=single.find(id=key+other)
                if el:el.decompose()
        for el in single.select('.tgl-pager'):el.decompose()
        for el in single.select('.tgl-pages a'):
            if el.get('data-tgl')!=area:el.decompose()
        if area=='C':
            el=single.find(id='tgl-a-toc-follow')
        else:el=single.find(id='tgl-c-one-scroll')
        if el:el.decompose()
        for script in single.find_all('script'):
            code=script.string or ''
            if "const keys=['A','B','C','D']" in code:
                code=code.replace("const keys=['A','B','C','D']",f"const keys=['{area}']")
                start=code.index('function route(){');end=code.index('window.tglIsC',start)
                route="function route(){let h=hash();return ['C',cRoutes.includes(h)?h:'market'];}" if area=='C' else "function route(){let h=hash();return ['A',h.startsWith('A/')?h.slice(2):''];}"
                script.string=code[:start]+route+code[end:]
        single.title.string=f'태웅로직스 | {area} 개별 브리핑보드'
        single_path=separate/f'{area}_dashboard.html'
        single_path.write_text(str(single),encoding='utf8')
        written.append(single_path)
    if b_html:
        (separate/'B_dashboard.html').write_bytes(b_html.read_bytes())
        written.append(separate/'B_dashboard.html')
    return {'source_sha256':SOURCE_SHA256,'old_pdf_sha256':OLD_PDF_SHA256,'report_sha256':V3_SHA256,
            'reference_edits':changes,'combined_bytes':combined.stat().st_size,
            'b_input_sha256':digest(b_html.read_bytes()) if b_html else None,
            'output_sha256':{p.relative_to(output).as_posix():digest(p.read_bytes()) for p in written}}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--pdf', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    p.add_argument('--b-html', type=Path)
    a=p.parse_args()
    if a.source.resolve()==(a.output/'02_ABCD_통합브리핑보드.html').resolve():
        raise ValueError('원본 HTML과 출력 경로를 분리하세요.')
    result=build(a.source,a.pdf,a.output,a.b_html)
    receipt=a.output.with_name(a.output.name+'_build_audit.json')
    receipt.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('완료:',result['combined_bytes'],'bytes; PDF SHA-256:',result['report_sha256'])


if __name__=='__main__':
    main()
