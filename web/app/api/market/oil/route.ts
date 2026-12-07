/* 국제유가 조회 API
 * 입력: lib/market-data/oil.ts
 * 출력: 유가 JSON 응답
 * 주의: 공통 API 캐시 및 인증을 적용한다.
 */
import { loadOil, OIL_SOURCE } from "@/lib/market-data/oil";
import { marketRoute } from "@/lib/market-data/server";

// 공통 인증과 캐시가 적용된 조회 핸들러를 연결한다.
export const GET = marketRoute(OIL_SOURCE, loadOil);
