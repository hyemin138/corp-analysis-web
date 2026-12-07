"""A 연구보고서의 표·그림·문구를 생성한다.

입력: a_build.py 결과 및 원문 근거 / 출력: A의 Markdown 보고서.
주의: 최종 보고서 v3 자체를 생성하는 코드는 아니다."""
import json,math
from pathlib import Path
import numpy as np
import pandas as pd
from a_build import INPUT,RAW,METRICS,GROUP_NAMES,read
def fmt(v,n=2):
    """표시용 숫자의 자릿수를 정리한다."""
    return 'NA' if pd.isna(v) else f'{v:,.{n}f}'
def pct(v):
    """비율을 백분율로 표시한다."""
    return fmt(v*100)+'%' if pd.notna(v) else 'NA'
def table(headers,rows):
 """보고서용 표를 생성한다."""
 def clean(x):
     """표시 문자열을 정리한다."""
     return str(x).replace('|','/').replace('\n',' ')
 return '| '+' | '.join(map(clean,headers))+' |\n|'+'|'.join(['---']*len(headers))+'|\n'+'\n'.join('| '+' | '.join(map(clean,r))+' |' for r in rows)+'\n'
def picture(key,caption):
    """보고서에 그림과 근거 파일을 연결한다."""
    return f'\n![{caption}](figures/{key}.png)\n\n*{caption}. 각 점·계열의 근거: [figure_data/{key}.csv](figure_data/{key}.csv).*\n'
def reports(out,m,g,stats,pos,b,s):
 """분석표와 근거를 활용해 보고서를 생성한다."""
 A=out/'A';p=m[(m.period_type=='FY')&(m.role=='primary')];t=p[p.company_id=='taewoong'].sort_values('year');latest=t[t.year==2025].iloc[0];names=dict(zip(m.company_id,m.company));fy25=p[p.year==2025];bridge=b[(b.period_type=='FY')&(b.year==2025)];bt=bridge[bridge.company_id=='taewoong'].iloc[0]
 def write(name,text):
     """보고서 파일을 저장한다."""
     (A/name).write_text(text.strip()+'\n',encoding='utf-8')
 def source(c):
  """보고서의 출처 문구를 구성한다."""
  e=pd.read_csv(A/'evidence_register.csv');z=e[(e.company_id==c)&(e.kind=='business_detail')]
  r=z.iloc[0];return f'[{r.published_date} 공식 보고서]({r.url}) · {r.evidence_id}'
 business_notes={
 'taewoong':('해상·항공 포워딩, 철도/CIS·프로젝트·ISO탱크, 창고·해외법인','석유화학·플랜트/배터리 시설물류; 한국·CIS·미주·중국 등','종합물류와 종속법인·연결조정을 구별. 고정자산/외주가 혼재'),
 'hansol':('글로벌·컨테이너·계열 물류·3PL/로지스유','한솔 계열 화주와 해외 법인; 국내 창고·운송망','국제운송 주선 중첩. 계열고객 비중과 낮은 유형자산 비중이 태웅과 다름'),
 'intergis':('하역·육운·해운·포워딩 및 부수 유통','동국 철강 화주군; 국내 항만·중국/동남아 해외망','포워딩 명시. 2025 연결 하역 1,408억·운송 2,088억·해운 2,114억·포워딩 등 1,480억. 선박/항만 노출'),
 'kctc':('컨테이너/중량물·항만/CY/CFS·3PL, 국제 해상포워딩','국내 주요 항만·내륙·수도권 물류센터, 선사/화주','부분 직접중첩·경계 uncertain. 포워딩 근거는 영업개황 서술 1건이며 부문별 포워딩 매출은 미공시. 2025 별도 운송31.59%, 중량물22.27%, 소화물32.75%; 연결매출 구성으로 오용 금지'),
 'hanex':('국내 특수화물·국제물류 운송주선·유통/3PL','화학 화주; 중국·베트남·싱가포르 법인','부분 직접중첩·경계 uncertain. 2025 연결 국내운송38.87%, 국제13.65%, 유통45.88%; 국제만으로 전사 동질성 보증 불가'),
 'cj':('계약물류(CL)·택배·글로벌·건설','다산업 화주, 국내 택배망·광범위 해외 연결망','글로벌 포워딩 중첩. 태웅 대비 연결매출 약11배; 택배·건설 혼합'),
 'hanjin':('물류·택배·해상/항공 포워딩 글로벌·에너지','국내 허브/항만과 미국·중국·아시아·유럽 파트너망','글로벌 직접중첩. 2025 별도 택배56.5%, 글로벌11.6%; 연결사업비중과 구분'),
 'dongbang':('항만하역·육상/해상·초중량물·3PL','철강·조선·유통; 전국 항만·해외 프로젝트','인접도 프로젝트물류 중첩. 2025 연결 사업표(합계가 연결매출과 일치) 하역25.9%, 자동차운송37.4%, 선박27.2%; 선박/특수설비 차이'),
 'sebang':('벌크하역·컨테이너/철도·보관·중량물','곡물·철강·수지 등; 전국 항만/내륙 및 연안/동남아','2025 별도 운송61.2%, 하역22.9%, 보관12.7%; 관계기업투자로 자산분모 차이'),
 'sunkwang':('항만하역·곡물/컨테이너 터미널·창고','국내 항만 인프라·벌크/컨테이너','항만특화 산업비교. 높은 마진과 자산집약도를 포워더의 목표 마진으로 취급하지 않음'),
 'yusung':('운송·철강유통·휴게시설 관련 사업 및 투자','철강 산업/국내 운송; 관계기업 투자자산','산업비교. 2025 휴게시설 계약종료와 사업축소, NI/총자산의 투자성과 영향'),
 'glovis':('물류·자동차선 해운·CKD 및 중고차 유통','자동차 captive/글로벌 완성차망','auxiliary: 총액 유통매출·선박·계열물량 혼합'),
 'hmm':('컨테이너 정기선 중심 해운','국제 항로·선박 운임 노출','auxiliary: 선사/매입운임 공급자 성격도 존재'),
 'panocean':('벌크·비벌크 해운·곡물무역','국제 벌크 화물/선박 네트워크','auxiliary: 선박/무역 매출·화종 노출'),
 'klcs':('벌크/LNG 전용선','장기 운송계약·에너지 화주','auxiliary: 선박·장기계약 구조'),
 'kss':('가스/케미칼 탱커','가스·화학 화주/국제 해운','auxiliary: 화학 화종 중첩과 포워딩 사업모형 차이'),
 'heung':('석유화학 해상운송 탱커','아시아 화학 화물/선박','auxiliary: 화학 노출은 겹쳐도 선박자산·운임구조 다름')}
 bz=[]
 for r in g[g.analysis_included].itertuples():
  service,market,caveat=business_notes[r.company_id];x=fy25[fy25.company_id==r.company_id]
  if not len(x):x=m[(m.company_id==r.company_id)&(m.period=='FY2025')]
  z=x.iloc[0];bz.append([r.company,r.business_class,service,market,pct(z.ppe_assets),caveat,source(r.company_id)])
 selection='# 경쟁사 선정과 사업구조\n\n직접 경쟁은 **공식 자료에서 관측되는 사업영역의 중첩**이다. 동일 입찰·고객, 고객별 점유율 또는 시장점유율은 이 연구에서 입증되지 않았다. 비교의 단위는 연결회사 전체이므로 일부 서비스가 겹친다는 사실과 전사 이익구조의 동질성을 구별한다.\n\n'
 selection+='후보 22개에서 eligible 연결 primary 11개(태웅 포함), auxiliary 6개를 유지했다. 태웅 제외 고정 분류는 직접6·인접2·산업비교2다. 직접은 명시적 국제 포워딩/복합물류 중첩을 포함하며 한익스프레스·KCTC는 부분중첩의 경계가 불확실하다. 이 두 회사까지 빠진 핵심4와 직접+인접8, 전체10을 결과의 민감도 비교로 사용한다. 재무거리로 사업 분류하지 않았다.\n\n'
 selection+='초기 DESIGN의 core4·인접4는 상세 원문 확인 전 잠정 요약이었다. 상세 II장을 확인하면서 한익스프레스 국제물류13.65% 및 KCTC 국제 해상포워딩 실적이 명시됨을 확인하여 신규 그룹 통계 계산 전에 직접6·인접2로 고쳤다. 변경 이유와 고정 n은 [business_classification.json](inputs/business_classification.json)에 저장했다. 기존 v2 수치를 알고 있었으므로 이를 결과 비열람 사전등록으로 주장하지 않는다.\n\n'
 selection+=table(['회사','분류','중첩 서비스','산업·지역·네트워크','PPE/자산 FY25','비교 한계 / 부문 근거','공식 출처·증거ID'],bz)
 selection+='\n유형자산/자산은 기말 대안이며 사용권자산의 포함/별도 표기가 회사별로 달라 실제 자산소유율의 완전한 지표가 아니다. 세방·유성의 투자자산과 선광/해운사의 시설·선박은 회전율 분모를 다르게 만든다. 지역은 공시한 거점/서비스망이며 지역별 연결 매출 비중으로 변환하지 않았다. 고객·노선·화물별 독립 손익·점유율은 NA다.\n\n'
 selection+='삼일은 연결 재무제표 미작성으로 연결 비교에서 제외하고 별도 6행을 보조 입력에 보존했다. 국보는 FY2023–25 연결 감사의견 거절과 절차 제한으로 제외했으며 손실 자체를 이유로 제외하지 않았다. 동방선기는 선박배관 제조, SG글로벌은 자동차시트, 한솔홀딩스는 지주/복합연결 및 중복 위험으로 제외했다. 후보와 원 사유·URL은 [peer_groups.csv](peer_groups.csv), 사업 원문 발췌·위치·SHA는 [evidence_register.csv](evidence_register.csv)에 있다.\n'
 write('COMPETITOR_SELECTION_AND_BUSINESS.md',selection)
 # Annual financial performance.
 annual=table(['연도','매출 억원','성장','OP 억원','GPM','OPM','NIM','CFO율','SGA/GP','평균회전율','평균ROA','평균ROE'],[[int(r.year),fmt(r.revenue/1e8),pct(r.revenue_growth),fmt(r.op/1e8),pct(r.gp_margin),pct(r.op_margin),pct(r.net_margin),pct(r.cfo_margin),pct(r.sga_gp_burden),fmt(r.asset_turnover_average),pct(r.roa_average),pct(r.roe_average)] for r in t.itertuples()])
 balance=table(['연도','유동비율 배','부채/자산','부채/자본 배','기말 회전율','평균 회전율','CFO-OP 억원','본표SGA율','영업대손율'],[[int(r.year),fmt(r.current_ratio),pct(r.liabilities_assets),fmt(r.liabilities_equity),fmt(r.asset_turnover_closing),fmt(r.asset_turnover_average),fmt(r.cfo_minus_op/1e8),pct(r.sga_margin),pct(r.bad_debt_margin)] for r in t.itertuples()])
 fin='# 재무성과와 분모\n\n'
 fin+=f'태웅의 FY2025 연결 매출은 {fmt(latest.revenue/1e8)}억원으로 {pct(latest.revenue_growth)} 증가했지만 OP는 {fmt(latest.op/1e8)}억원, OPM은 {pct(latest.op_margin)}였다. FY2020 대비 매출은 {fmt(latest.revenue/t.iloc[0].revenue)}배다. 그러나 2021–22 운임 급등기의 높은 이익률을 정상 이익률로 고정할 근거는 없다.\n\n'+annual
 fin+=picture('a01_long_term','연간 매출과 OP의 경로: 연결 5사, FY2020–2025')
 fin+='원금액에서 독립 계산했다. GP·OP·NI·CFO는 당해 매출, SGA/GP는 양의 GP, 유동비율은 유동부채, 부채비율은 자산/자본을 각각 분모로 한다. NI는 연결 전체 순이익이며 지배주주 귀속 NI와 섞지 않았다. ROA·ROE는 전년말과 당년말 평균, 회전율도 평균 총자산을 기본으로 하고 기말 대안을 별도 저장했다. 이는 리스/관계기업/연결편입의 영향을 제거한 운영자산 수익률이 아니다.\n\n'+balance
 fin+='\nFY2019가 없어 2020 성장률·평균ROA/ROE/회전율은 NA다. 평균잔액의 유효 연도는 FY2021–25다. 직전 OP≤0이면 OP 성장률은 NA로 하고 금액변화만 보고한다. 자본≤0인 흥아해운 FY2020의 기말 ROE와 이를 시작잔액으로 쓰는 FY2021 평균 ROE는 NA다. 이자비용·이자보상배율은 원문상 구별된 이자비용 미수집으로 NA이며 금융비용 전체나 0으로 채우지 않았다.\n\n'
 fin+='COGS 음수 9행(CJ·한진·HMM, FY2023–25)은 원문 비용표기이므로 양수 비용으로 정규화했다. 이 9행의 SGA도 음수 표기여서 함께 정규화한다. 이후 `other_operating_items = OP − GP + sga_expense`를 별도 저장한다. 부호를 고친 뒤 CJ·한진·HMM의 큰 원시 잔차는 실제 기타영업손익이 아니라 표시 부호에서 왔는지 검산한다. 인터지스의 본표 SGA 밖 영업대손은 잔차에 음의 기여로 남기고, 대손 위치를 통일한 SGA는 별도 열로만 제공한다. 유성 FY2023–25 SGA는 원문에서 단일 행을 확정하지 못해 NA이며 GP−OP로 소급 채우지 않는다.\n\n'
 fin+=picture('a06_cfo_op','2025 CFO와 OP의 매출 대비 비율: 전체 primary 11사')
 fin+='태웅의 영업현금흐름은 2025년 흑자이지만 이익과 현금의 경로는 일치하지 않는다. 2021년에는 높은 OP와 음의 CFO가 함께 나타났다. CFO−OP는 비현금비용·운전자본·세금 등 합성 차이이므로 차이를 모두 미수금 회수나 이익의 질로 귀속하지 않는다.\n\n'
 ar=read('finance_cash_ar_volume.csv');ar=ar[ar.metric.isin(['1년 초과','매출채권 총액','매출채권 대손충당금','매출채권 순액'])&ar.period.isin(['FY24','FY25','26M9'])]
 fin+='매출채권 정의는 본표 라벨·계약자산·기타채권 혼합 가능성이 있어 **전사 DSO 순위는 산출하지 않았다**. 태웅은 주석상 매출채권 순액/총액/충당금과 기간 대손을 따로 확인했다. 2025년 1년 초과 채권 잔액은 24.27→195.31억원, 2026년 9월에는 210.43억원으로 더 늘었다. 2026년 구성비 하락은 단기 채권 증가의 분모 효과를 포함하므로 장기채권 회수 완료로 볼 수 없다.\n\n'
 fin+=table(['기간','채권 항목','억원','공식 표 위치'],[[r.period,r.metric,fmt(r.value/1e8),r.source] for r in ar.itertuples()])
 fin+='\n채권 증거는 `SUP_finance_cash_ar_volume_*`, 원문 `finance_taewoong_fy.html#1464/1468`, `finance_taewoong_q3_other.html#1/5`다. 공시 주석 천원 정밀도와 본표 원 단위를 구별했다. KCTC는 계약자산 포함 가능, 한솔·인터지스도 원문 채권 라벨을 보존한다. 모든 회사의 채권연령/충당금 구성 동일성은 미확인이다.\n\n[원금액·산출지표 전체](financial_metrics.csv) · [정의](variable_definitions.csv) · [결측표](missingness.csv) · [URL·발행일·보고기간·위치·SHA](evidence_register.csv)\n'
 write('FINANCIAL_PERFORMANCE.md',fin)
 # Relative position and robustness, computed rather than assumed.
 relative='# 상대위치와 비교집단 민감도\n\n중앙값·Q1/Q3는 태웅을 제외한 유효 n≥5에서만 산출했다. 고정 그룹 n과 실제 지표 n을 구별한다. 인접은 n2이므로 개별값·최소/최대만 제시하고 순위를 만들지 않는다. 직접6, 직접+인접8, 전체10은 분포가 가능하고 핵심4는 개별 비교다. 순위는 높은 값부터 1인 관측 순위이며 태웅 포함 유효 n+1개 중 순위다. 백분위나 높은 값이 바람직하다는 점수는 아니다.\n\n'
 relative+='대손율의 유효 비교 n=3은 대손이 확인된 4사에서 태웅을 제외한 선택적 부분집합이다. 해당 순위는 본문에 인용하지 않고 회사별 개별값만 활용한다.\n\n'
 for key in ['revenue_growth','asset_turnover_average','op_margin','cfo_margin']:
  q=pos[(pos.group=='all_primary')&(pos.metric==key)].sort_values('year');ss=stats[(stats.group=='all_primary')&(stats.metric==key)].set_index('year');nvalid=int(q.taewoong_value.notna().sum());ab=int((q.target_minus_median>0).sum())
  relative+=f'**{METRICS[key][0]}**: 유효 {nvalid}개 연도 중 전체 primary 중앙값보다 높은 연도는 {ab}개다.\n\n'
  mult=1 if key=='asset_turnover_average' else 100
  relative+=table(['연도','태웅','타사n','Q1','중앙값','Q3','범위 min~max','태웅 관측순위'],[[int(r.year),fmt(r.taewoong_value*mult),int(r.valid_n),fmt(ss.loc[r.year].q1*mult),fmt(ss.loc[r.year]['median']*mult),fmt(ss.loc[r.year].q3*mult),fmt(ss.loc[r.year]['min']*mult)+'~'+fmt(ss.loc[r.year]['max']*mult),r.rank_label] for r in q.itertuples()])+'\n'
 relative+=picture('a03_relative_history','전체 primary 내 태웅의 연도별 관측 순위')
 relative+='FY2025 핵심 4지표를 사업군별로 다시 비교했다. 아래는 값을 높은 순으로 나열했을 때의 관측 위치이며 인접 n2는 순위 대신 개별값을 읽어야 한다.\n\n'
 relrows=[]
 for group in GROUP_NAMES:
  for key in ['revenue_growth','asset_turnover_average','op_margin','cfo_margin']:
   r=pos[(pos.group==group)&(pos.metric==key)&(pos.year==2025)].iloc[0];st=stats[(stats.group==group)&(stats.metric==key)&(stats.year==2025)].iloc[0];mult=1 if key=='asset_turnover_average' else 100
   relrows.append([GROUP_NAMES[group],METRICS[key][0],int(r.group_n),int(r.valid_n),fmt(r.taewoong_value*mult),fmt(st['median']*mult),fmt(st['min']*mult)+'~'+fmt(st['max']*mult),r.rank_label])
 relative+=table(['집단','지표','고정n','유효n','태웅','중앙값','타사 min~max','관측위치'],relrows)
 relative+=picture('a04_group_sensitivity','FY2025 비교집단의 개별 관측과 태웅')
 relative+='FY2025 성장률과 평균자산회전율은 직접6·직접+인접8·전체10에서 모두 높은 값 순위 2위이며, 인접 동방·세방의 두 값보다도 높다. OPM은 직접/전체에서 낮은 위치이며 인접 두 회사보다도 낮다. **CFO율의 취약성은 완전히 집단 불변이 아니다**: 직접6과 전체10의 중앙값 아래지만 인접에서는 동방보다 높고 세방보다 낮다. 한익스프레스의 음의 OPM/CFO가 태웅보다 낮다는 반례도 있다.\n\n'
 trend=[]
 for group in ['direct','direct_adjacent','all_primary']:
  for key in ['revenue_growth','asset_turnover_average','op_margin','cfo_margin']:
   z=pos[(pos.group==group)&(pos.metric==key)];valid=z.taewoong_value.notna();above=int((z.target_minus_median>0).sum());trend.append([GROUP_NAMES[group],METRICS[key][0],int(valid.sum()),above,int(valid.sum())-above])
 relative+=table(['집단','지표','태웅 유효 연도','타사 중앙값 위 연도수','중앙값 이하 연도수'],trend)
 relative+='\n**OPM 취약은 2025년의 급락이며 장기 상수는 아니다**. FY2020–24에는 모두 전체 primary 중앙값 위였고 FY2025에 10/11로 하락했다. **CFO는 2022년이 명확한 반례**다: CFO율9.91%, 전체11개 중2위였으며 나머지5년에는 중앙값 아래다. 매출성장도 2023년 −42.00%, 전체11개 중11위로 뒤집혔다. 평균자산회전율은 유효 5년 모두 전체 중앙값 위였으나 자산구조/매출 총액인식 차이를 감안해야 한다.\n\n'
 relative+='성장과 회전율을 전 기간의 불변 강점으로 표현하지 않는다. 성장에는 2023년 매출 감소라는 반례, 현금에는 고이익기 음의 CFO와 최근 M9 음의 CFO라는 반례가 있다. 최근 연도에서 관측한 OPM/CFO의 상대적 낮음도 다른 기간으로 소급해 단정하지 않는다. 선광의 높은 하역마진과 유성의 투자자산/NI 비중은 전체 primary 중앙값의 경제적 의미를 제한한다. 직접과 인접의 사업비중을 가중 평균할 공통 세그먼트 매출은 미확인이다.\n\n'
 relative+=picture('a08_strengths_limits','연도·지표별 원수치와 관측 위치: 색을 종합점수로 해석하지 않음')
 relative+='[그룹별 전체 연도/지표 통계](group_statistics.csv) · [태웅 상대위치](relative_position.csv) · [사업 분류 고정](inputs/business_classification.json)\n'
 write('RELATIVE_POSITION.md',relative)
 # Accounting and counterexamples.
 cost='# 비용 브리지와 성장의 반례\n\n'
 cost+=f'태웅의 2024→2025 OP 변화는 {fmt(bt.op_change/1e8)}억원이다. ΔGP {fmt(bt.gp_effect/1e8)}억원, 대손 변화 기여 {fmt(bt.bad_debt_effect/1e8)}억원, 대손 제외 SGA 변화 기여 {fmt(bt.other_sga_effect/1e8)}억원으로 닫힌다. 감소액 대비 각각 {pct(bt.gp_effect/bt.op_change)}, {pct(bt.bad_debt_effect/bt.op_change)}, {pct(bt.other_sga_effect/bt.op_change)}다. 이는 공시된 계정의 회계적 기여이며 운임·수요·인력 또는 개별 고객 원인의 인과 기여율이 아니다.\n\n'
 cost+=table(['회사','매출변화 억원','OP변화 억원','OPM변화 %p','GP 기여','대손 기여','기타SGA 기여','기타영업 기여','잔차 원'],[[r.company,fmt(r.revenue_change/1e8),fmt(r.op_change/1e8),fmt(r.op_margin_change*100),fmt(r.gp_effect/1e8),fmt(r.bad_debt_effect/1e8),fmt(r.other_sga_effect/1e8),fmt(r.other_operating_ex_bad_debt_effect/1e8),fmt(r.split_bridge_residual,0)] for r in bridge[bridge.company_id.isin(['taewoong','hansol','intergis','kctc'])].itertuples()])
 cost+=picture('a10_accounting_bridge','4사 2025 OP 변화와 GP 하위 분해')
 cost+='회계 부호는 비용 증가에 음의 이익 기여를 부여한다. 대손은 이미 포함된 SGA에서 한 번만 분해하며 OP에서 다시 빼지 않는다. 인터지스의 별도표시 영업대손은 `other_operating_items` 안의 음의 기여에서 분리하므로 기타SGA는 본표SGA와 같다. 대손 미확인 회사는 그 기여를 0으로 채우지 않으며 GP·본표SGA·기타영업의 합계 브리지와 구별한다. 유성 SGA NA는 미분해 잔차를 가상의 SGA로 명명하지 않는다. 전체의 브리지/비용 부호는 [accounting_bridge.csv](accounting_bridge.csv)와 [financial_metrics.csv](financial_metrics.csv)에 보존했다.\n\n'
 cost+=f'태웅 GP 변화의 하위 분해는 전년 GPM×매출변화 {fmt(bt.gp_revenue_scale_effect/1e8)}억원 + 당년매출×GPM변화 {fmt(bt.gp_margin_effect/1e8)}억원 = {fmt(bt.gp_effect/1e8)}억원이다. 첫 항에 판매단가·환율·구성·물량이 함께 들어 있으므로 이를 물량효과라고 부르지 않는다. 회사 IR은 해상운임 하락·거래처 충당금 추가 인식을 설명했지만 공시만으로 운임 변화의 개별 손익을 식별할 수 없다. 같은 IR은 영업외 외환차손도 설명하지만 OP 브리지에는 포함하지 않았다. [회사 FY2025 설명](https://www.e-tgl.com/kr/cs/cs_news_view.do?boardSeq=NOTICE-20260225-163438-897871), 발행 2026-02-25; 근거 문구·해시는 IR 증거행이다.\n\n'
 cost+=picture('a05_cost_margins','GP·OP·영업대손 위치를 통일한 비용율')
 cost+='급여는 433.20→514.65억원, 판관비 감가상각비는 47.97→70.14억원으로 증가했다. 이 두 항의 변화는 대손 제외 SGA 증가의 약79.0%다. 인원·임금·연결편입의 개별 기여는 미공시다. 투자 현금지출과 당기 상각비는 인식시점이 달라 동일한 항목으로 합산하지 않았다. [판관비 주석 원수치](inputs/finance_sga_note.csv), 공식 FY보고서 표593/596.\n\n'
 counter=pd.DataFrame(s['counterexamples']);save_counter=counter.copy();save_counter.to_csv(A/'counterexamples.csv',index=False,encoding='utf-8-sig',lineterminator='\n',float_format='%.15g')
 q=counter[counter.year==2025]
 cost+='전체 primary의 전년 금액에서 `매출증가·OP감소`와 `매출감소·OP증가`를 기계적으로 선정했다. 불리한 경우만 고르지 않았다. FY2025 사례는 아래와 같다.\n\n'
 cost+=table(['회사','유형','매출성장','매출증감 억원','OP증감 억원','OPM'],[[r.company,r.case,pct(r.revenue_growth),fmt(r.revenue_change/1e8),fmt(r.op_change/1e8),pct(r.op_margin)] for r in q.itertuples()])
 cost+=picture('a02_growth_op','2025 매출 성장과 OP 증감의 반대 사례')
 cost+='한솔은 매출 감소와 OP 개선이 함께 발생했다. 태웅·인터지스·KCTC 및 기타 전체 패널 사례는 같은 분류 규칙으로 남겼다. 기업별 제품·고객·자산이 달라 동시기의 반대 방향은 단일 운임 설명의 충분성을 약화시키지만 특정 경영조치의 인과효과를 입증하지 않는다. 한솔 법인합병, 인터지스 해외법인·해운, KCTC 물류센터의 실제 조치는 기존 국내 사례 연구를 교차 참고했으며 해당 조치가 전사 OP 변화를 유발했다고 단정하지 않았다. [장기 모든 반례](counterexamples.csv) · [사례 및 공식 원문표](inputs/korean_actions.csv) · [기존 사례 원수치](inputs/korean_metrics.csv)\n\n'
 m9=m[m.period_type=='M9'];cost+='2026년 M9 회복은 동기 4사 개별 비교로 제한한다.\n\n'
 cost+=table(['회사','기간','매출 억원','GPM','OP 억원','OPM','CFO 억원','CFO율'],[[r.company,r.period,fmt(r.revenue/1e8),pct(r.gp_margin),fmt(r.op/1e8),pct(r.op_margin),fmt(r.cfo/1e8),pct(r.cfo_margin)] for r in m9.itertuples()])
 cost+=picture('a09_m9_recovery','2025/2026 M9 개별 4사 비교: 태웅 제외 n3, 분위수 없음')
 cost+='태웅은 누적 매출 +27.97%, OP 55.15→222.46억원, OPM 0.67→2.10%로 회복했다. 그러나 GPM은 9.34→8.78%로 낮아졌고 CFO는 +79.03→−161.68억원으로 악화됐다. 2026M9 OPM은 비교한 3사보다 여전히 낮다. 대손 감소 +64.31억원, GP 증가 +156.41억원, 대손 제외 SGA 증가 −53.42억원이 OP 개선 +167.31억원을 설명한다. 단독 3분기 수치와 M9를 합치지 않았고, M9 평균/기말 ROA·ROE·회전율은 전부 NA다. [2026 태웅 분기보고서](https://dart.fss.or.kr/dsaf001/main.do?rcpNo=20261112000238), 2026-11-12; 본표와 대손 주석의 표/행은 증거등록부에 있다.\n\n'
 cost+='2026 사업표와 연결 손익 매출은 약0.34억원 차이가 나므로 금융 지표에는 연결 본표를 사용했다. 2026 사업표 처리량/TEU에는 전년동기 범위와 반기 차감 결과의 큰 불연속이 있어 연결 매출을 TEU로 나누어 운임/단가로 추정하지 않았다. 9월30일 인수의 취득 이전 매출을 9개월 연결 성장에 합산하지 않았다. 회복 지속 여부는 향후 총이익률, 대손 제외 SGA, 채권 회수/장기 경과 잔액과 현금흐름으로 확인해야 한다.\n'
 write('COST_BRIDGE_AND_COUNTEREXAMPLES.md',cost)
 distance='# 기존 재무거리의 보조적 지위\n\n기존 FY2025 6지표 RobustScaler 거리만 복사해 제시했다. 신규 fitting·K 선정·군집 재탐색은 0회다. 재무지표 값의 근접(`financial_similarity`)과 공식 서비스 중첩(`business_competition`)은 별개다.\n\n'
 near=read('taewoong_nearest_firms.csv');distance+=table(['거리순','회사','기존 거리','사업 분류'],[[i+1,r.company,fmt(r.robust_feature_distance,4),g[g.company_id==r.company_id].business_class.iloc[0]] for i,r in enumerate(near.itertuples())])
 distance+=picture('a07_nearest_auxiliary','기존 재무거리: 해석 보조이며 경쟁 분류/유효 peer 인증이 아님')
 distance+='인터지스 1.99, 동방 2.30, 한솔 2.51, KCTC 2.55가 근접하지만 각각 선박·항만·계열화주·국내 3PL 구성은 다르다. 동방은 재무상 가까워도 본 연구의 보수적 사업분류에서는 인접이다. 같은 분할의 유성은 거리7.92로 인터지스보다 훨씬 멀다. 기존 10:1 분할은 선광의 특이 마진/자산구조를 분리한 탐색 결과이며 나머지 9사를 동질 경제집단으로 검증하지 않는다. 기존 ARI p10=0과 최소군집1, 불안정 판정은 변경하지 않는다. 새 보고서의 기본 비교집단은 공식 사업자료의 고정 분류다.\n\n[기존 입력 거리](inputs/taewoong_nearest_firms.csv) · [기존 결과 복사본](inputs/summary.json)\n'
 write('DISTANCE_AUXILIARY.md',distance)
 # Single complete report, all figures embedded where relevant; no enormous raw tables.
 intro='# 태웅로직스 사업구조·재무성과·상대위치 종합 분석\n\n기준일 2026-11-23. FY2020–2025 연결 연간과 2025/2026M9를 분리했다. 기존 결과를 아는 후속 기술·비교 연구이며 신규 군집·예측모형을 만들지 않았다.\n\n'
 intro+='태웅의 2025년은 외형 성장과 수익성 악화가 함께 관측된 해다. 매출 +7.04%에도 OP가 408.23→22.50억원으로 줄었으며 총이익 감소·대손 증가·그 외 SGA 증가가 함께 작용했다. 2025 성장·평균회전율의 높은 상대위치는 사업군 변경에도 유지됐지만 CFO는 인접2사 사이여서 모든 비교군에서 취약하다는 단정은 성립하지 않는다. OPM은 2020–24에는 전체 primary 중앙값보다 높아 장기 취약으로 소급할 수 없고, CFO도 2022년9.91%의 강한 반례가 있다. 2026M9 OP 회복은 총이익률 완전 회복이나 현금흐름 회복을 뜻하지 않는다.\n\n'
 main=intro+'\n\n'.join(x.replace('# ','## ',1) for x in [selection,fin,relative,cost,distance])
 main+='\n\n## 재현·근거·제약\n\n`python -B code/a_build.py`는 로컬 A/inputs와 A/sources에서 산출물을 재생성한다. 필요한 패키지는 기존 Python의 pandas/numpy/matplotlib/lxml이며 설치·vendor 변경은 하지 않았다. `python -B -m unittest discover -s tests -p test_a_*.py`로 독립 검사를 실행한다. byte 재현은 `tests/test_a_reproduction.py`가 임시 신규 출력 폴더에서 두 번 실행하여 비교한다. 실제 결과·로그는 [logs](logs/)에 기록한다. 파일 수정 범위는 A/**, code/a_*.py, tests/test_a_*.py, dashboard/a_*이며 기존 원 연구는 쓰지 않았다.\n\n'
 main+='원 계정·셀 계보, URL·발행일·기간·위치·SHA-256은 evidence_register와 inputs/lineage_manifest를 따른다. 재무거리 원문은 동결 보조값이다. 연결범위 변경, 매출의 총액/순액 인식, 사용권자산, 투자자산, 계열 화주·산업·지역 구성은 동일한 경제 단위의 비교를 제한한다. 항로/거래처별 판매·매입운임과 동일 고객 입찰은 미확인이다. 미확인 이자비용·DSO 비교가능성·미분해 SGA는 NA로 남겼다. 원인 후보와 회계적 계정 기여를 구별했다. 독립 산출물 QA와 최종 PDF는 총괄이 수행한다.\n'
 write('A_FINAL_RESEARCH_REPORT.md',main)
 write('README_REPRODUCE.md','''# A 오프라인 재현

프로젝트 루트에서 기존 Python 3.13 및 pandas/numpy/matplotlib/lxml로 실행한다. 설치나 vendor 변경은 필요하지 않다.

```
python -B code/a_build.py
python -B -m unittest discover -s tests -p "test_a_*.py" -v
```

단일 builder는 네트워크를 호출하지 않으며 A/inputs와 A/sources만 읽는다. `--output-root PATH`로 신규 위치에 같은 CSV/JSON/도표/보고서를 만든다. 데이터는 입력 패널 129행에서 연결 eligible primary11+auxiliary6, FY102행 및 별도 M9 8행을 사용한다. 원문 검증은 저장된 amount_evidence의 실제 HTML 셀을 다시 읽는다.

`a_prepare.py`는 최초 입력 복사 도구로 재현에 필요하지 않다. `a_inspect_inputs.py`는 원문 탐색 기록 도구다. 실제 결과는 logs/validation.json과 logs/reproduction.json 및 logs/test_run.txt를 확인한다. dashboard/a_contract.json이 전용 데이터 계약이며 summary.json의 최상위 키/변수정의/한계와 CSV 키를 명시한다.
''')
