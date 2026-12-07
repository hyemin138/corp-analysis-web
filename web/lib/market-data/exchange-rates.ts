/* 원/달러 환율 수집과 기간 자료 관리
 * 입력: lib/market-data/korea-exim.ts, 조회 날짜
 * 출력: 환율 시계열 및 조회 상태
 * 주의: 미공표일과 조회 실패를 구분한다.
 */
import { fetchKoreaEximRate, koreaEximDate, koreaEximKey, weekdaysEndingOn } from "./korea-exim";
import { MarketDataError } from "./server";
import type { MarketData, Observation } from "./types";

export const EXCHANGE_SOURCE = "한국수출입은행";
const HISTORY_DAYS = 365;
const BATCH_SIZE = 8;
const rates = new Map<string, Observation | null>();
let unpublished: { day: string; retryAt: number } | undefined;

// 최근 공표된 환율을 찾아 캐시에 반영한다.
async function latestRate(today: string, timestamp: number, key: string) {
  const signal = AbortSignal.timeout(8000);
  for (const day of weekdaysEndingOn(today, 10)) {
    const cached = rates.get(day);
    if (cached === null || (day === today && unpublished?.day === day && timestamp < unpublished.retryAt)) continue;
    if (cached) return cached;

    const rate = await fetchKoreaEximRate(day, key, signal);
    if (!rate && day === today) {
      unpublished = { day, retryAt: timestamp + 5 * 60 * 1000 };
      continue;
    }
    rates.set(day, rate);
    if (rate) return rate;
  }
  throw new MarketDataError("최근 한국수출입은행 고시 환율을 찾지 못했습니다.");
}

// 최신 환율과 과거 관측값을 순차적으로 조회한다.
export async function loadExchangeRates(now = new Date()): Promise<MarketData> {
  // 1. 최신 공표 환율과 조회 범위 확인
  const key = koreaEximKey();
  const hasHistory = rates.size > 0;
  const today = koreaEximDate(now);
  const latest = await latestRate(today, now.getTime(), key);
  const days = weekdaysEndingOn(latest.date, HISTORY_DAYS);
  const earliest = days.at(-1)!;
  for (const day of rates.keys()) {
    if (day < earliest) rates.delete(day);
  }

  // 2. 누락된 과거 관측값을 배치 조회
  let notice: string | undefined;
  const batch = hasHistory ? days.filter((day) => !rates.has(day)).slice(0, BATCH_SIZE) : [];
  if (batch.length) {
    const signal = AbortSignal.timeout(8000);
    const results = await Promise.allSettled(batch.map(async (day) => {
      rates.set(day, await fetchKoreaEximRate(day, key, signal));
    }));
    const failure = results.find((result) => result.status === "rejected");
    if (failure) {
      const detail = failure.reason instanceof MarketDataError ? failure.reason.message : "이전 환율 조회가 지연되었습니다.";
      notice = `${detail} 새로고침으로 이어서 조회할 수 있습니다.`;
    }
  }

  // 3. 확인된 날짜의 시계열과 조회 상태 반환
  const reviewed = days.findIndex((day) => !rates.has(day));
  const coveredDays = reviewed === -1 ? days : days.slice(0, reviewed);
  const observations = coveredDays.flatMap((day) => {
    const rate = rates.get(day);
    return rate ? [rate] : [];
  }).reverse();

  return {
    series: [{ id: "EXIM_USDKRW", label: "원/달러 매매기준율", unit: "KRW/USD", observations }],
    historyPending: reviewed !== -1 && !notice,
    notice,
  };
}
