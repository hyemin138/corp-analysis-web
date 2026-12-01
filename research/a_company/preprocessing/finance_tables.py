from pathlib import Path
import csv,json,hashlib,re
from functools import lru_cache
from fractions import Fraction as F
from research.runtime import area_root
ROOT=area_root("a_company")
from lxml import html
def doc(source):
    data = (ROOT/"sources"/f"finance_{source}.html").read_bytes()
    encoding="euc-kr" if re.search(br'charset\s*=\s*["\']?(?:euc-kr|ks_c_5601|cp949)',data[:3000],re.I) else "utf-8"
    return html.fromstring(data.decode(encoding))


def clean(text):
    return " ".join(text.split())


def tables(source):
    return [[[clean(" ".join(td.itertext())) for td in row.xpath("./td|./th")]
             for row in table.xpath("./tr|./thead/tr|./tbody/tr|./tfoot/tr")]
            for table in doc(source).xpath("//table")]

