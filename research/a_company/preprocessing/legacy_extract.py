"""Table-level disclosure evidence helpers; integer amounts only."""
from pathlib import Path
from functools import lru_cache
from lxml import html
import re, csv, json, hashlib, argparse

from research.runtime import area_root
ROOT=area_root('a_company')
OUT=ROOT/'legacy_panel'
OLD=ROOT

def source_path(s):
 if (OUT/'raw'/f'{s}.html').exists(): return OUT/'raw'/f'{s}.html'
 if s.startswith('target_'): return OLD/'sources'/f'{s}.html'
 return OLD/'sources'/f'finance_{s}.html'

def decode(b):
 enc='cp949' if re.search(br'charset\s*=\s*["\x27]?(?:euc-kr|ks_c_5601|cp949)',b[:3000],re.I) else 'utf-8'
 return b.decode(enc)

def clean(s): return ' '.join(s.split())
def norm(s): return re.sub(r'\s|[ⅠⅡⅢⅣⅤⅥⅦⅧⅨⅩ.ㆍ·]','',s)

@lru_cache(None)
def tables(s):
 doc=html.fromstring(decode(source_path(s).read_bytes()))
 return [[[clean(' '.join(c.itertext())) for c in row.xpath('./td|./th')]
   for row in t.xpath('./tr|./thead/tr|./tbody/tr|./tfoot/tr')] for t in doc.xpath('//table')]

def number(s):
 s=s.strip().replace('−','-')
 if s in ('-','–','—'): return 0
 negative=s.startswith('(')
 if negative:
  if not s.endswith(')'):raise ValueError(s)
  s=s[1:-1]
 elif s.startswith('-'):negative=True;s=s[1:]
 if not re.fullmatch(r'(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.0+)?',s): raise ValueError(s)
 v=int(re.sub(r'\.0+$','',s.replace(',','')))
 return -v if negative else v

def amounts(row):
 out=[]
 for ci,c in enumerate(row[1:],1):
  # Note references are excluded by requiring comma grouping or an explicit dash/zero.
  if ',' in c or c in ('-','0') or re.fullmatch(r'\(?-?\d{5,}\)?',c):
   try: out.append((ci,number(c)))
   except ValueError: pass
 return out

def matches(s,pat):
 for ti,tt in enumerate(tables(s)):
  for ri,r in enumerate(tt):
   if r and re.search(pat,norm(r[0])): yield ti,ri,r

