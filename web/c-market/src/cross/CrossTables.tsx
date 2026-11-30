import type {CrossData} from './types';
import {num,singleDropRange} from './analysis';
const f=(v:number|null,d=3)=>v===null?'—':v.toLocaleString('ko-KR',{minimumFractionDigits:d,maximumFractionDigits:d});

const MONTHLY_VARIABLES:Record<string,{name:string;unit:string;definition:string}>={
 b_suez_share:{name:'지정32개국 PE·PP 수출 비중',unit:'분수(0~1)',definition:'지정32개국 PE·PP 중량 / 한국 전체 3품목 수출 중량'},
 b_suez_yoy_pct:{name:'지정32개국 PE·PP 중량 YoY',unit:'%',definition:'같은 월의 전년 대비 수출 순중량 변화율'},
 c_cape_suez_log_ratio:{name:'희망봉−수에즈 통항 log1p 차이',unit:'log1p 차이',definition:'log(1+희망봉 mean7)−log(1+수에즈 mean7)의 월평균; 단순 로그비 아님'},
 c_suez_mean7:{name:'수에즈 통항 직전7일 평균의 월평균',unit:'척/일',definition:'KCCI 발표일에 정렬된 컨테이너선 mean7의 월평균; 달력월 일별 합계가 아님'},
 c_KCCI:{name:'KCCI 종합 월평균',unit:'지수 pt',definition:'원 교차 코드의 완전입력 발표일 평균'},
 c_europe_relative:{name:'유럽·지중해 대 미주 상대운임',unit:'평균 로그지수차',definition:'mean(ln KNEI,ln KMDI)−mean(ln KUWI,ln KUEI)의 월평균'},
};
export function MonthlyVariable({id}:{id:string}){const m=MONTHLY_VARIABLES[id];return m?<div className="variable-label"><strong>{m.name}</strong><small>{m.unit} · {id}</small><span>{m.definition}</span></div>:<span>{id} · 정의 확인 필요</span>;}

export function AnnualCrossTable({data}:{data:CrossData}){return <><div className="table-wrap"><table data-testid="annual-cross-table"><thead><tr><th>연도</th><th>태웅 연결 GPM %</th><th>태웅 연결 OPM %</th><th>직접6사 OPM 중앙값 %</th><th>PE·PP 중량 YoY 연평균 %</th><th>제품단가 YoY 연평균 %</th><th>HHI 연평균(0~1)</th><th>KCCI 분기평균의 연평균 pt</th></tr></thead><tbody>{data.datasets.annual.map(r=><tr key={String(r.year)}><td>{String(r.year)}</td><td>{f(num(r,'a_tw_gp_margin')===null?null:num(r,'a_tw_gp_margin')!*100)}</td><td>{f(num(r,'a_tw_op_margin')===null?null:num(r,'a_tw_op_margin')!*100)}</td><td>{f(num(r,'a_direct_median_op_margin')===null?null:num(r,'a_direct_median_op_margin')!*100)}</td><td>{f(num(r,'b_weight_yoy_pct_avg'))}</td><td>{f(num(r,'b_price_yoy_pct_avg'))}</td><td>{f(num(r,'b_hhi_avg'),4)}</td><td>{f(num(r,'c_kcci_mean_avg'),2)}</td></tr>)}</tbody></table></div><div className="caption">원 CSV의6행을 그대로 표시합니다. A의 분수 재무비율만100배해%로 표시하고, 이미%인 B YoY는 재변환하지 않습니다. —는 미관측이며0이 아닙니다. B/C는 원 생성 코드의 분기값 연평균으로, 연간 합산중량 성장률·전체 발표일 가중평균과 다를 수 있습니다. 직접6개사 중앙값입니다. 전체10개사 중앙값과 혼합하지 않습니다.</div></>;}

export function VolatilitySensitivity({data}:{data:CrossData}){const s=singleDropRange(data),lags=data.datasets.lags.filter(r=>r.indicator==='c_mean_volatility8');return <details className="detail-block"><summary>분기 변동성–마진: 제외·0~2분기 시차 민감도</summary><p>대상은 ABC15분기의 <b>8발표 운임 변동성 분기평균(c_mean_volatility8)과 종합물류 사업표 단일분기 마진</b>입니다. 연간6개 분석이나 운임수준·모든 지표의 결과가 아닙니다.</p><p>단일 분기 제외15경우(각유효n14)의 Spearman 범위 {f(s.min,6)}~{f(s.max,6)}. 전체 Q4 제외는 유효n12, {f(s.allQ4,6)}로 별도입니다.</p><div className="table-wrap"><table><thead><tr><th>기존 시차(분기)</th><th>유효 분기n</th><th>Spearman</th><th>원 p값</th></tr></thead><tbody>{lags.map(r=><tr key={String(r.lag_quarters)}><td>{String(r.lag_quarters)}</td><td>{num(r,'n')}</td><td>{f(num(r,'spearman'),6)}</td><td>{f(num(r,'spearman_p'),6)}</td></tr>)}</tbody></table></div><p>기존 저장 결과입니다. 이 시차별 p는9지표 동시점 Holm 보정값과 다르며, 가장 유리한 시차를 골라 원인 결론을 만들지 않습니다.</p></details>;}
