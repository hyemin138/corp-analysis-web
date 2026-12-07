/* 시장 데이터 공통 자료형 정의
 * 입력: 시장 API 및 컴포넌트의 자료 구조
 * 출력: TypeScript 타입
 * 주의: 성공과 실패 응답을 구분한다.
 */
export type Observation = { date: string; value: number };

export type MarketSeries = {
  id: string;
  label: string;
  unit: string;
  observations: Observation[];
};

export type MarketData = {
  series: MarketSeries[];
  historyPending?: boolean;
  notice?: string;
};

export type MarketResponse =
  | { success: true; data: MarketData; source: string; fetchedAt: string; error: null }
  | { success: false; data: null; source: string; fetchedAt: null; error: string };
