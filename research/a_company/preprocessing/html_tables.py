from pathlib import Path
import csv,json,hashlib,re
from functools import lru_cache
from fractions import Fraction as F
from research.runtime import area_root
ROOT=area_root("a_company")
from lxml import html
def norm(s):return re.sub(r'\s|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ.ㆍ·]','',s)


@lru_cache(maxsize=150)
def tables(p):
 b=p.read_bytes();enc='cp949' if re.search(br'charset\s*=\s*["\x27]?(?:euc-kr|ks_c_5601|cp949)',b[:3000],re.I) else 'utf-8'; doc=html.fromstring(b.decode(enc))
 return [[[ ' '.join(' '.join(c.itertext()).split()) for c in r.xpath('./td|./th')] for r in t.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr')] for t in doc.xpath('//table')]

