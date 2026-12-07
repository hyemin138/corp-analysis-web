/* 원/달러 환율 조회 API
 * 입력: lib/market-data/exchange-rates.ts
 * 출력: 환율 JSON 응답
 * 주의: 캐시 시간은 5분이다.
 */
import { EXCHANGE_SOURCE, loadExchangeRates } from "@/lib/market-data/exchange-rates";
import { marketRoute } from "@/lib/market-data/server";

// 공통 인증과 캐시가 적용된 조회 핸들러를 연결한다.
export const GET = marketRoute(EXCHANGE_SOURCE, loadExchangeRates, 5 * 60 * 1000);
