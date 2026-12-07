/* 시장 API 공통 인증, 캐시, 오류 처리
 * 입력: 시장 데이터 수집 함수, 로그인 세션
 * 출력: 공통 JSON HTTP 응답
 * 주의: 응답은 private/no-store로 전달한다.
 */
import { getSession } from "@/lib/auth/session";
import type { MarketData, MarketResponse } from "./types";

// 시장 데이터 오류에 HTTP 상태를 함께 저장한다.
export class MarketDataError extends Error {
  // 오류 메시지와 응답 상태를 초기화한다.
  constructor(message: string, public status = 502) {
    super(message);
  }
}

// 조회용 과거 시작일을 계산한다.
export function historyStart() {
  const start = new Date();
  start.setUTCDate(start.getUTCDate() - 405);
  return start.toISOString().slice(0, 10);
}

// 인증과 캐시 및 오류 처리를 적용한 API 핸들러를 만든다.
export function marketRoute(source: string, load: () => Promise<MarketData>,
  cacheTtl = 15 * 60 * 1000) {
  let cached: Extract<MarketResponse, { success: true }> | undefined;
  let pending: Promise<Extract<MarketResponse, { success: true }>> | undefined;

  return async function GET() {
    // 1. 사용자 인증 확인
    if (!(await getSession())) return Response.json({ success: false, data: null, source, fetchedAt: null, error: "로그인이 필요합니다." }, { status: 401, headers: { "Cache-Control": "private, no-store" } });
    try {
      // 2. 캐시 유효성 확인 및 중복 요청 병합
      if (!cached || cached.data.historyPending || cached.data.notice || Date.now() - Date.parse(cached.fetchedAt) >= cacheTtl) {
        pending ??= load().then((data) => {
          cached = {
            success: true, data, source,
            fetchedAt: new Date().toISOString(), error: null,
          };
          return cached;
        }).finally(() => { pending = undefined; });
        await pending;
      }
      return Response.json(cached, { headers: { "Cache-Control": "private, no-store" } });
    } catch (error) {
      // 3. 오류를 공통 응답 형식으로 변환
      const known = error instanceof MarketDataError;
      const body: MarketResponse = {
        success: false, data: null, source, fetchedAt: null,
        error: known ? error.message : "데이터 제공기관에 연결할 수 없습니다. 잠시 후 다시 시도해 주세요.",
      };
      return Response.json(body, {
        status: known ? error.status : 502,
        headers: { "Cache-Control": "private, no-store" },
      });
    }
  };
}
