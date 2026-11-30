import{DATASETS,type CrossData,type CrossAnalysisProvider}from'./types.ts';
export function validateCrossData(value:unknown):CrossData{
 const d=value as CrossData;
 if(!d||d.schemaVersion!=='c-cross-review/1.0'||d.approval!=='TEAM_REVIEW_ONLY'||d.researchStatus!=='CONDITIONAL_REVIEW'||!d.datasets||!d.fields||!Array.isArray(d.sources)||!Array.isArray(d.limitations))throw new Error('지원하지 않는 교차분석 스냅샷입니다.');
 if(!DATASETS.every(key=>Array.isArray(d.datasets[key])&&d.datasets[key].length>0&&Array.isArray(d.fields[key])))throw new Error('필수 교차 자료·정의서가 누락됐습니다.');
 for(const[key,n]of Object.entries({quarterly:15,annual:6,monthly:46,bCorrelations:4,countrySet:32}))if(d.datasets[key as keyof CrossData['datasets']].length!==n)throw new Error('기존 검수 표본과 다릅니다. 새 판본을 검토하세요.');
 if(d.sources.length!==19||d.sources.some(x=>!/^([a-f0-9]{64})$/.test(x.sha256)))throw new Error('출처와 해시 기록을 확인하세요.');
 for(const key of DATASETS)for(const row of d.datasets[key]){if(Object.hasOwn(row,'tw_sales_region'))throw new Error('미확정 분류 tw_sales_region은 사용하지 않습니다.');for(const v of Object.values(row))if(typeof v==='number'&&!Number.isFinite(v))throw new Error('유한하지 않은 숫자입니다.');}
 for(const[key,date]of [['quarterly','quarter'],['annual','year'],['monthly','year_month']] as const){const values=d.datasets[key].map(r=>String(r[date]));if(new Set(values).size!==values.length||values.some((v,i)=>i>0&&v<=values[i-1]))throw new Error('기간 정렬·중복을 확인하세요.');}
 const tests=['b_weight_yoy_pct','b_price_yoy_pct','b_hhi','c_kcci_mean','c_kcci_qoq_pct','c_falling_week_share','c_mean_change4','c_mean_volatility8','c_cape_suez_log_ratio'];
 if(d.datasets.tests.length!==9||!tests.every(key=>d.datasets.tests.filter(r=>r.indicator===key).length===1))throw new Error('기존9지표 검정 기록이 누락·중복됐습니다.');
 for(const row of d.datasets.tests)if(!['n','pearson','spearman','pearson_p','spearman_p','pearson_p_holm9','spearman_p_holm9'].every(k=>typeof row[k]==='number'&&Number.isFinite(row[k])))throw new Error('검정별 수치·표본 기록을 확인하세요.');
 if(d.datasets.periods.length!==2||d.datasets.periods[0].months!==12||d.datasets.periods[1].months!==34||!d.datasets.periods.every(r=>['b_suez_ton','b_suez_share'].every(k=>typeof r[k]==='number')))throw new Error('지정 기간 비교의12/34개월과 값이 누락됐습니다.');
 if(![2020,2021,2022,2023,2024,2025].every(y=>d.datasets.annual.some(r=>r.year===y))||d.datasets.peerCosts.length!==42)throw new Error('연간 비교의 기존6연도/42행 판본을 확인하세요.');
 return d;
}
export class LocalCrossAnalysisProvider implements CrossAnalysisProvider{
 private readonly url:string;
 constructor(url=`${import.meta.env.BASE_URL}data/cross-analysis.json`){this.url=url;}
 async load(signal?:AbortSignal):Promise<CrossData>{const r=await fetch(this.url,{signal});if(!r.ok||!r.headers.get('content-type')?.includes('application/json'))throw new Error('내부 교차분석 자료를 가져오세요. 본 C 화면은 이 시안 자료 없이도 실행됩니다.');let d:unknown;try{d=await r.json();}catch{throw new Error('교차분석 JSON이 손상되었습니다.');}return validateCrossData(d);}
}
export const createCrossAnalysisProvider=():CrossAnalysisProvider=>new LocalCrossAnalysisProvider();
