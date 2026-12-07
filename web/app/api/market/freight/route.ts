/* 부산발 해상운임 조회 API
 * 입력: lib/market-data/freight.ts
 * 출력: 운임 JSON 응답
 * 주의: 캐시 시간은 1시간이다.
 */
import { KCCI_SOURCE, loadKcciHistory } from "@/lib/market-data/freight";
import { marketRoute } from "@/lib/market-data/server";

// 공통 인증과 캐시가 적용된 조회 핸들러를 연결한다.
export const GET = marketRoute(KCCI_SOURCE, loadKcciHistory, 60 * 60 * 1000);
