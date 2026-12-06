"""기존 A 분석 결과의 그래프와 근거 데이터를 생성한다.

입력: a_build.py 계산 결과 / 출력: A/figures, A/figure_data.
주의: 원본은 Windows 맑은 고딕 글꼴을 요구한다."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from a_build import ROOT,INPUT,METRICS,GROUP_NAMES,save,sha
RED='#cf443b';BLUE='#286887';GRAY='#8c9ba6';DARK='#213642'
def render(m,stats,pos,b,out):
 """분석 결과로 그래프를 생성한다."""
 font=Path('C:/Windows/Fonts/malgun.ttf')
 if font.exists():font_manager.fontManager.addfont(str(font));plt.rcParams['font.family']='Malgun Gothic'
 else:raise RuntimeError('Malgun Gothic font required; do not install packages or silently replace')
 plt.rcParams.update({'font.size':11,'axes.unicode_minus':False,'axes.spines.top':False,'axes.spines.right':False,'figure.facecolor':'#ffffff','axes.labelcolor':DARK,'text.color':DARK,'axes.titleweight':'bold','savefig.facecolor':'white'})
 ao=out/'A';(ao/'figures').mkdir(parents=True,exist_ok=True);(ao/'figure_data').mkdir(exist_ok=True);catalog=[]
 primary=m[(m.role=='primary')&(m.period_type=='FY')];latest=primary[primary.year==2025].copy();names=dict(zip(m.company_id,m.company))
 def finish(fig,key,title,data,subtitle,unit):
  """그림과 그림별 데이터 및 출처를 저장한다."""
  fig.suptitle(title,x=.055,y=.99,ha='left',fontsize=21,fontweight='bold')
  fig.text(.055,.943,subtitle,fontsize=11,color='#566876')
  origin='기존 v2 동결 A/taewoong_nearest_firms.csv → inputs 복사본; 신규 fitting 0회' if key=='a07_nearest_auxiliary' else '보관 DART·KIND 연결 원문 → A/financial_metrics.csv; 비용부호·기간·결측 보존'
  fig.text(.055,.018,'출처: '+origin+'  |  단위: '+unit,fontsize=9,color='#566876')
  fig.subplots_adjust(top=.86,bottom=.12,left=.09,right=.96,wspace=.30,hspace=.42)
  p=ao/'figures'/f'{key}.png';fig.savefig(p,dpi=220,metadata={'Software':'A offline research builder'});plt.close(fig)
  datafile=ao/'figure_data'/f'{key}.csv';save(datafile,data)
  catalog.append(dict(id=key,title=title,path=p.relative_to(out).as_posix(),figure_data=datafile.relative_to(out).as_posix(),unit=unit,dpi=220,source='Cached official reports; evidence_register.csv',sha256=sha(p)))
 # 1: actual long-run company amounts rather than a universe-sized combined total.
 ids=['taewoong','hansol','intergis','kctc','dongbang'];d=primary[primary.company_id.isin(ids)][['company_id','company','year','revenue','op','op_margin']]
 fig,axes=plt.subplots(1,2,figsize=(16,8))
 palette={'taewoong':RED,'hansol':'#d98c24','intergis':'#359a82','kctc':BLUE,'dongbang':'#8d6ab1'}
 for c in ids:
  z=d[d.company_id==c]
  for ax,col in zip(axes,['revenue','op']):ax.plot(z.year,z[col]/1e8,label=names[c],color=palette[c],lw=3.3 if c=='taewoong' else 1.8,marker='o',ms=5)
 axes[0].set(title='연결 매출',ylabel='억원');axes[1].set(title='연결 영업이익',ylabel='억원')
 for ax in axes:ax.set_xticks(range(2020,2026));ax.grid(axis='y',alpha=.2)
 axes[1].legend(loc='upper right',fontsize=10)
 finish(fig,'a01_long_term','외형 확대와 영업이익의 방향은 같았나?',d,'FY2020–2025 · 핵심 비교 5사(태웅 포함) · 동일 연결 범위의 연간 관측', '억원')
 # 2: growth/OP movement in 2025, including opposite cases.
 d=latest[['company_id','company','year','revenue_growth','op_change','op_margin','business_class']].copy()
 fig,ax=plt.subplots(figsize=(16,9));ax.axhline(0,color=GRAY,lw=1);ax.axvline(0,color=GRAY,lw=1)
 offsets={'taewoong':(8,-16),'cj':(8,10),'dongbang':(8,-18),'intergis':(-50,12),'kctc':(7,10),'hansol':(-105,-5),'sunkwang':(8,20),'hanjin':(7,10)}
 for r in d.itertuples():
  ax.scatter(r.revenue_growth*100,r.op_change/1e8,s=150 if r.company_id=='taewoong' else 65,c=RED if r.company_id=='taewoong' else BLUE,zorder=3)
  ax.annotate(r.company,(r.revenue_growth*100,r.op_change/1e8),xytext=offsets.get(r.company_id,(7,8)),textcoords='offset points',fontsize=11,fontweight='bold' if r.company_id=='taewoong' else 'normal')
 ax.set(xlabel='매출 성장률 (%)',ylabel='영업이익 증감 (억원)');ax.grid(alpha=.15)
 finish(fig,'a02_growth_op','2025년 매출 성장만으로 이익 변화를 설명할 수 있나?',d,'FY2024 → FY2025 · 전체 primary 11사 · 좌상단은 매출감소·OP증가, 우하단은 매출증가·OP감소','%, 억원')
 # 3 observed ranks, primary only; missing FY2020 not connected.
 keys=['revenue_growth','asset_turnover_average','op_margin','cfo_margin'];d=pos[(pos.group=='all_primary')&pos.metric.isin(keys)].copy();fig,axes=plt.subplots(2,2,figsize=(16,10))
 for ax,key in zip(axes.flat,keys):
  z=d[d.metric==key].sort_values('year');ax.plot(z.year,z.rank_high_first,color=RED,lw=3,marker='o');ax.invert_yaxis();ax.set_ylim(11.6,.4);ax.set_xticks(range(2020,2026));ax.set_yticks([1,3,5,7,9,11]);ax.set_title(METRICS[key][0]);ax.set_ylabel('높은 값부터 순위')
  for r in z.itertuples():
   if pd.notna(r.rank_high_first):ax.annotate(f'{int(r.rank_high_first)}/{int(r.rank_denominator)}',(r.year,r.rank_high_first),xytext=(0,10 if r.rank_high_first>=10 else -17),textcoords='offset points',ha='center',fontsize=10)
  ax.grid(alpha=.18)
 finish(fig,'a03_relative_history','태웅의 상대위치는 장기간 유지됐나?',d,'FY2020–2025 · 태웅 제외 비교 n=10 · 2020 성장·평균회전율 NA · 관측 순위이며 백분위 아님','순위 / 전체 관측 n=11')
 # 4 group sensitivity: all individual observations, quantiles only n>=5.
 ids_by_group={'direct':latest[latest.business_class=='direct'].company_id.tolist(),'adjacent':latest[latest.business_class=='adjacent'].company_id.tolist(),'direct_adjacent':latest[latest.business_class.isin(['direct','adjacent'])].company_id.tolist(),'all_primary':latest[latest.company_id!='taewoong'].company_id.tolist(),'core_four_sensitivity':['hansol','intergis','cj','hanjin']}
 records=[];fig,axes=plt.subplots(2,2,figsize=(17,11));groups=list(ids_by_group)
 for ax,key in zip(axes.flat,keys):
  mult=1 if 'turnover' in key else 100;t=latest[latest.company_id=='taewoong'][key].iloc[0]*mult
  ax.axhline(t,color=RED,lw=2,label='태웅')
  for i,group in enumerate(groups):
   z=latest[latest.company_id.isin(ids_by_group[group])][['company_id','company',key]].dropna();v=z[key]*mult
   ax.vlines(i,v.min(),v.max(),color=GRAY,lw=1.5)
   jit=np.linspace(-.14,.14,len(z)) if len(z)>1 else [0]
   ax.scatter(np.full(len(z),i)+jit,v,color=BLUE,alpha=.8,s=35,zorder=3)
   if len(v)>=5:ax.plot([i-.23,i+.23],[v.median()]*2,color=DARK,lw=3);ax.vlines(i,v.quantile(.25),v.quantile(.75),color=DARK,lw=6,alpha=.5)
   for r in z.to_dict('records'):records.append(dict(group=group,metric=key,year=2025,company_id=r['company_id'],company=r['company'],raw_value=r[key],plotted_value=r[key]*mult,valid_n=len(z),taewoong_value=t))
  ax.set_xticks(range(len(groups)),[f'{GROUP_NAMES[g]}\nn={len(ids_by_group[g])}' for g in groups],fontsize=9);ax.set_title(METRICS[key][0]);ax.set_ylabel('회' if 'turnover' in key else '%');ax.grid(axis='y',alpha=.15)
 axes[0,0].legend(fontsize=10)
 finish(fig,'a04_group_sensitivity','사업 비교군을 바꾸면 강점과 취약점도 바뀌나?',pd.DataFrame(records),'FY2025 · 태웅 제외 · 점=개별사, 선=최소/최대, n≥5만 굵은 중앙값·Q1–Q3 · 인접 n2는 순위 없음','%, 회')
 # 5 gross margin/SGA/bad debt; original-SGA vs separate bad-debt explicitly shown.
 ids=['taewoong','hansol','intergis','kctc'];d=m[(m.company_id.isin(ids))&(m.period_type=='FY')&(m.year.isin([2024,2025]))][['company_id','company','year','gp_margin','op_margin','sga_margin','bad_debt_margin','outside_sga_bad_debt','sga_operating_margin']];fig,axes=plt.subplots(1,2,figsize=(16,9))
 for i,c in enumerate(ids):
  z=d[d.company_id==c].sort_values('year');xs=np.array([i*3,i*3+1]);axes[0].bar(xs,z.gp_margin*100,color=RED if c=='taewoong' else BLUE,alpha=.7);axes[0].scatter(xs,z.op_margin*100,color=DARK,s=45,zorder=4)
  axes[1].plot(xs,z.sga_operating_margin*100,marker='o',color=RED if c=='taewoong' else BLUE,lw=2);axes[1].bar(xs,z.bad_debt_margin*100,color=RED if c=='taewoong' else GRAY,alpha=.5)
 axes[0].set(title='막대: GPM / 점: OPM',ylabel='%');axes[1].set(title='선: 영업대손 위치 통일 SGA율 / 막대: 영업대손율',ylabel='%')
 for ax in axes:ax.set_xticks([0.5,3.5,6.5,9.5],[names[c]+'\n2024 → 2025' for c in ids]);ax.axhline(0,color=GRAY,lw=.8);ax.grid(axis='y',alpha=.15)
 finish(fig,'a05_cost_margins','태웅의 마진 하락은 다른 회사와 같은 크기였나?',d,'FY2024–2025 · 연결 4사 · 인터지스 본표 SGA 밖 대손을 한 번 포함 · 음수 대손은 환입 순액','%')
 # 6 operating profit versus CFO (margin), no ratio OP denominators.
 d=latest[['company_id','company','year','op_margin','cfo_margin','cfo_minus_op']];fig,axes=plt.subplots(1,2,figsize=(17,9));lim=[-2,38]
 off={'taewoong':(8,0),'hanex':(8,-16),'yusung':(-73,10),'sebang':(-40,-18),'intergis':(-70,-5),'hansol':(10,10),'kctc':(12,-14),'hanjin':(-25,16),'cj':(10,0),'dongbang':(10,0)}
 for j,ax in enumerate(axes):
  ax.plot(lim,lim,ls='--',color=GRAY,lw=1,label='CFO=OP');ax.axhline(0,color=GRAY,lw=.8);ax.axvline(0,color=GRAY,lw=.8)
  for r in d.itertuples():
   if j==1 and (r.op_margin*100>6 or r.cfo_margin*100>10):continue
   ax.scatter(r.op_margin*100,r.cfo_margin*100,color=RED if r.company_id=='taewoong' else BLUE,s=140 if r.company_id=='taewoong' else 65,zorder=3)
   if j==1 or r.company_id in ['taewoong','sunkwang']:ax.annotate(r.company,(r.op_margin*100,r.cfo_margin*100),xytext=off.get(r.company_id,(8,8)),textcoords='offset points',fontsize=10,fontweight='bold' if r.company_id=='taewoong' else 'normal')
  ax.set(xlabel='영업이익/매출 (%)',ylabel='영업현금흐름/매출 (%)');ax.grid(alpha=.15)
 axes[0].set(xlim=(-2,25),ylim=(-3,38),title='전체 primary n=11');axes[0].legend(loc='upper left');axes[1].set(xlim=(-1.5,6),ylim=(-2,10),title='저마진 영역 확대: 표시 n=10 (선광은 왼쪽)')
 finish(fig,'a06_cfo_op','이익과 현금의 전환은 어떤 차이를 보이나?',d,'FY2025 · 전체 primary 11사 · CFO에는 운전자본·비현금조정·세금 등 포함 · 원인 추정 아님','% (CFO-OP 원금액은 figure_data)')
 # 7 frozen distance auxiliary.
 d=pd.read_csv(INPUT/'taewoong_nearest_firms.csv');d['year']=2025;d['distance_rank']=range(1,len(d)+1);d['business_class']=d.company_id.map(dict(zip(m.company_id,m.business_class)));fig,ax=plt.subplots(figsize=(16,9));ax.barh(d.company[::-1],d.robust_feature_distance[::-1],color=[BLUE if k=='direct' else GRAY for k in d.business_class[::-1]]);ax.set_xlabel('기존 6지표 RobustScaler 유클리드 거리 (무단위)')
 for i,v in enumerate(d.robust_feature_distance[::-1]):ax.text(v+.12,i,f'{v:.2f}',va='center',fontsize=10)
 finish(fig,'a07_nearest_auxiliary','재무상 가까운 회사는 사업 경쟁사와 같나?',d,'FY2025 기존 동결 거리 · 태웅 제외 n=10 · 재학습 0회 · 거리 순서로 사업군을 정하지 않음','무단위 거리')
 # 8 strengths and weaknesses: raw metric table-like heatmap value cells and rank, no percentile.
 items=['revenue_growth','asset_turnover_average','op_margin','cfo_margin','roa_average','roe_average','current_ratio','liabilities_assets'];d=pos[(pos.group=='all_primary')&pos.metric.isin(items)].copy();fig,ax=plt.subplots(figsize=(16,10));ax.set_xlim(-.5,5.5);ax.set_ylim(len(items)-.5,-.5)
 for j,key in enumerate(items):
  for i,year in enumerate(range(2020,2026)):
   r=d[(d.metric==key)&(d.year==year)].iloc[0];v=r.taewoong_value;rank=r.rank_high_first
   color='#f2f5f6' if pd.isna(v) else '#e1eef3' if rank<=5 else '#f8e7e3' if rank>=7 else '#f2f5f6'
   ax.add_patch(plt.Rectangle((i-.48,j-.46),.96,.92,color=color))
   unit=METRICS[key][1];txt='NA' if pd.isna(v) else f'{v*100:.1f}%' if unit=='fraction' else f'{v:.2f}회' if unit=='times' else f'{v:.2f}배'
   ax.text(i,j-.09,txt,ha='center',va='center',fontsize=12,fontweight='bold');ax.text(i,j+.22,'분모 없음' if pd.isna(rank) else f'{int(rank)}/{int(r.rank_denominator)} 높은값순',ha='center',va='center',fontsize=9,color='#566876')
 ax.set_xticks(range(6),range(2020,2026));ax.set_yticks(range(len(items)),[METRICS[k][0] for k in items]);ax.tick_params(length=0)
 for s in ax.spines.values():s.set_visible(False)
 finish(fig,'a08_strengths_limits','태웅의 강약점은 어느 해·지표에서 뒤집히나?',d,'FY2020–2025 · 태웅 및 비교 n10 · 색은 높은 값 순위의 구분일 뿐 좋음/나쁨 점수가 아님 · 낮은 부채비중은 별도 판단','%, 배, 회 / 관측순위')
 # 9 M9 separate comparison.
 d=m[m.period_type=='M9'][['company_id','company','year','period','revenue','op','gp_margin','op_margin','cfo','cfo_margin','bad_debt']].copy();fig,axes=plt.subplots(1,3,figsize=(17,8));ids=['taewoong','hansol','intergis','kctc']
 for ax,key,title in zip(axes,['revenue','op_margin','cfo_margin'],['매출 (억원)','영업이익률 (%)','CFO/매출 (%)']):
  for yr,shift,alpha in [(2025,-.18,.35),(2026,.18,.9)]:
   z=d[d.year==yr].set_index('company_id').loc[ids];v=z[key]/1e8 if key=='revenue' else z[key]*100;ax.bar(np.arange(4)+shift,v,width=.34,color=[RED,BLUE,BLUE,BLUE],alpha=alpha,label=f'{yr}M9')
  ax.set_xticks(range(4),[names[c] for c in ids],rotation=15,fontsize=10);ax.set_title(title);ax.axhline(0,color=GRAY,lw=.8);ax.grid(axis='y',alpha=.15)
 axes[0].legend(fontsize=10)
 finish(fig,'a09_m9_recovery','최근 9개월의 이익 회복은 현금도 회복시켰나?',d,'2025M9 vs 2026M9 · 연결 4사 · 태웅 제외 n3 개별값만 · 연간/분기 단독과 혼합하지 않음','억원, %')
 # 10 bridge closes with one bad-debt subtraction.
 d=b[(b.period_type=='FY')&(b.year==2025)&b.company_id.isin(ids)].copy();fig,axes=plt.subplots(1,2,figsize=(17,9));z=d.set_index('company_id').loc[ids]
 for ax,cols,title in [(axes[0],['gp_effect','bad_debt_effect','other_sga_effect','other_operating_ex_bad_debt_effect'],'2024 → 2025 OP 변화의 회계적 기여'),(axes[1],['gp_revenue_scale_effect','gp_margin_effect'],'GP 변화의 하위 분해')]:
  xs=np.arange(4);positive=np.zeros(4);negative=np.zeros(4);labels={'gp_effect':'GP 변화','bad_debt_effect':'대손 변화 효과','other_sga_effect':'기타 SGA 변화 효과','other_operating_ex_bad_debt_effect':'대손 제외 기타영업','gp_revenue_scale_effect':'전년GPM × 매출증가','gp_margin_effect':'당년매출 × GPM변화'}
  for col,color in zip(cols,[BLUE,RED,'#d7a34b',GRAY]):
   v=z[col].to_numpy()/1e8;bottom=np.where(v>=0,positive,negative);ax.bar(xs,v,bottom=bottom,label=labels[col],color=color,alpha=.8);positive+=np.where(v>0,v,0);negative+=np.where(v<0,v,0)
  ax.scatter(xs,z.op_change/1e8 if ax==axes[0] else z.gp_effect/1e8,color=DARK,marker='D',s=45,label='합계',zorder=4);ax.axhline(0,color=GRAY,lw=.8);ax.set_xticks(xs,[names[c] for c in ids]);ax.set_title(title);ax.set_ylabel('억원');ax.legend(fontsize=9,loc='lower right');ax.grid(axis='y',alpha=.15)
  ax.get_xticklabels()[0].set_color(RED);ax.get_xticklabels()[0].set_fontweight('bold')
 finish(fig,'a10_accounting_bridge','2025년 태웅 OP 감소 386억원은 어떤 계정에서 왔나?',d,'연결 4사 · 대손은 SGA 내부/별도위치에 한 번만 반영 · 규모·마진 항은 회계분해이며 물량·가격 인과효과 아님','억원')
 return catalog
