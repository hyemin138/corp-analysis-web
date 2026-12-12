"""팀 ZIP의 바이트 동일 파일만 기존 입력 계약에 복사하고 부족한 원자료를 보고한다."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
from analysis.c_external.runner.reproduce import specification, inside


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('zip',type=Path)
    p.add_argument('--work-dir',type=Path,default=Path('_local/work'))
    a=p.parse_args();index={};copied=[];missing=[]
    with zipfile.ZipFile(a.zip) as z:
        if z.testzip():
            raise ValueError('ZIP CRC 오류')
        for info in z.infolist():
            if not info.is_dir():
                data=z.read(info)
                index.setdefault(hashlib.sha256(data).hexdigest(),(info.filename,data))
        for entry in specification()['inputs']:
            if entry['generated_by'] or entry['lock_only']:
                continue
            hit=index.get(entry['sha256'])
            if not hit:
                missing.append(entry['path']);continue
            dest=inside(a.work_dir,entry['path']);dest.parent.mkdir(parents=True,exist_ok=True)
            if dest.exists() and hashlib.sha256(dest.read_bytes()).hexdigest()!=entry['sha256']:
                raise ValueError('다른 기존 입력을 덮어쓰지 않습니다: '+entry['path'])
            dest.write_bytes(hit[1]);copied.append({'source':hit[0],'input':entry['path']})
    print(json.dumps({'copied':copied,'additional_private_inputs_required':missing},ensure_ascii=False,indent=2))
    if missing:
        print('ZIP은 표준 분석 결과 묶음입니다. 부족한 원문·학습 입력 없이 전체 재현 완료로 표시하지 마세요.')


if __name__=='__main__':
    main()
