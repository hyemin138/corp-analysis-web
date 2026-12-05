import './research-story.css';

export function ResearchEntry(){
 return <section className="research-entry" aria-label="전체 연구에서 C의 역할">
  <div className="research-flow" aria-label="연구 순서"><span>A 기업진단</span><span aria-hidden="true">→</span><span>B 고객산업</span><span aria-hidden="true">→</span><strong>C 외부 시장</strong><span aria-hidden="true">→</span><span>교차분석·종합 결론 (위치 협의 중)</span></div>
  <h2>고객산업의 변화에서, 외부 물류환경의 관찰로</h2>
  <p>한국 PE·PP 수출 중량의 변화만으로 태웅의 종합물류 사업표 마진 악화를 충분히 설명하기는 어려웠습니다. 그렇다면 국제운임과 해상 통항환경에서는 어떤 변화가 있었을까요?</p>
  <small className="story-scope">B와 연결 문구 협의 중 · 앞선 분석의 설명력 제한이 C의 원인을 입증하지는 않습니다.</small>
  <details><summary>C가 제공하는 정보와 해석의 경계</summary><p>운임 수준·방향·변동성, 항로 차이, 통항환경과 EUMED 예측의 한계를 살펴봅니다. B의 설명이 충분하지 않다는 사실이 C의 원인을 입증하지는 않습니다. 시장 운임은 회사의 계약운임이 아니며, 통항량은 태웅 실제 물동량이 아닙니다. 설명용 시장 상태는 인과적 위험등급이 아닙니다.</p></details>
 </section>;
}

export function ResearchBridge({onContinue}:{onContinue?:()=>void}={}){
 return <section className="research-bridge" aria-label="C에서 교차분석으로 이어지는 질문">
  <span className="eyebrow">다음 연구 질문 · 팀 통합 준비</span>
  <h2>시장 변화는 기업·고객산업의 변화와 어떤 관계를 보일까요?</h2>
  <p>C에서 관찰한 운임·통항환경을 태웅의 수익성과 한국 PE·PP 수출 지표의 변화에 나란히 놓고, 어떤 동시 변화와 반례를 검토할 수 있을까요? 상관과 기간 비교로 실제 원인을 확정하지 않습니다.</p>
  <details><summary>교차분석·결론에 전달할 기준</summary><ul><li>분기15개·연간6개·월별46개 표본을 구분하고 검정별 유효 표본과 보정 여부를 표시합니다.</li><li>종합물류 사업표의 단일분기 총이익률과 연결 영업이익률을 구분합니다.</li><li>확인된 사실 / 탐색적 관계 / 미확인 원인 / 경영 점검을 나눕니다.</li></ul></details>
  <small>교차분석과 결론의 전체 프로젝트 최종 배치·제작 담당은 팀 공동 결정사항입니다. 현재 연결된 교차분석은 팀 승인 전 검토 시안입니다.</small>
  {onContinue&&<button className="button primary" onClick={onContinue}>교차분석 · 검토 열기</button>}
 </section>;
}
