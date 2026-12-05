"""비공개 통합 HTML과 승인된 PDF를 받아 로컬 제출본을 만든다. 데이터는 업로드하지 않는다."""
import argparse
import base64
import hashlib
import re
from pathlib import Path


def page_references(text):
    # 29쪽 판본과 v3 본문·표·그림을 대조한 대응: 기존 6~29쪽은 v3 7~30쪽.
    def shift(match):
        return re.sub(r'\d+', lambda n: str(int(n[0]) + (int(n[0]) >= 6)), match[0])
    text = re.sub(r'(?<![\w])pp?\.\s*\d+(?:\s*[~～·,–−-]\s*\d+)*', shift, text)
    text = re.sub(r'(?<!\d)\d+(?:[~～·]\d+)*쪽', shift, text)
    return text


def build(source, pdf, output, b_html=None):
    from bs4 import BeautifulSoup
    from pypdf import PdfReader
    if len(PdfReader(pdf).pages) != 31:
        raise ValueError('최종 v3 31쪽 PDF가 필요합니다.')
    original = source.read_text(encoding='utf-8-sig')
    soup = BeautifulSoup(original, 'html.parser')
    old_pdf = soup.find('script', id='tgl-research-pdf')
    if old_pdf is None:
        raise ValueError('기존 PDF 내장 영역이 없습니다.')
    old_pdf.string = base64.b64encode(pdf.read_bytes()).decode('ascii')
    changes = []
    for node in list(soup.find_all(string=True)):
        if node.parent.name in ['style'] or node.parent.get('id') in ['tgl-research-pdf','taewoong-offline-data']:
            continue
        value = str(node)
        revised = page_references(value)
        revised = revised.replace('2026.12, 30쪽', '2026.12, 31쪽')
        revised = revised.replace('최종_압축본.pdf', '최종_v3.pdf')
        if revised != value:
            changes.append({'before':value if len(value)<500 else '[기존 실행 스크립트 내 출처 문구]', 'after':revised if len(revised)<500 else '[페이지 대응표에 따른 출처 문구 수정]'})
            node.replace_with(revised)
    for a in soup.select('[data-tgl-report="download"]'):
        a['download'] = '태웅로직스_기말연구보고서_BOOST_최종_v3.pdf'
    output.mkdir(parents=True, exist_ok=True)
    combined = output/'02_ABCD_통합브리핑보드.html'
    combined.write_text(str(soup), encoding='utf8')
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
        (separate/f'{area}_dashboard.html').write_text(str(single),encoding='utf8')
    if b_html:
        (separate/'B_dashboard.html').write_bytes(b_html.read_bytes())
    return {'report_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest(),'reference_edits':changes,'combined_bytes':combined.stat().st_size}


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
    print('완료:',result['combined_bytes'],'bytes; PDF SHA-256:',result['report_sha256'])


if __name__=='__main__':
    main()
