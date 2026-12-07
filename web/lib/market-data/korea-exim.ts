/* 한국수출입은행 환율 API 요청 및 해석
 * 입력: 조회일, 서버 API 키
 * 출력: USD 매매기준율 또는 null
 * 주의: 키와 호출 한도 오류를 구분한다.
 */
import { MarketDataError } from "./server";
import type { Observation } from "./types";

const endpoint = "https://oapi.koreaexim.go.kr/site/program/financial/exchangeJSON";
const koreanDate = new Intl.DateTimeFormat("en-CA", {
  timeZone: "Asia/Seoul", year: "numeric", month: "2-digit", day: "2-digit",
});

// 서버 환율 API 키의 설정 여부를 확인한다.
export function koreaEximKey() {
  const key = process.env.KOREA_EXIM_API_KEY?.trim();
  if (!key || key === "REPLACE_WITH_YOUR_KOREA_EXIM_API_KEY") {
    throw new MarketDataError("한국수출입은행 환율을 보려면 KOREA_EXIM_API_KEY를 설정해 주세요.", 503);
  }
  return key;
}

// 날짜를 한국시간 기준 문자열로 변환한다.
export function koreaEximDate(now: Date) {
  return koreanDate.format(now);
}

// 지정 기간의 평일 날짜를 최신순으로 생성한다.
export function weekdaysEndingOn(end: string, daysBack: number) {
  const date = new Date(end + "T00:00:00Z");
  const days: string[] = [];
  for (let offset = 0; offset <= daysBack; offset++, date.setUTCDate(date.getUTCDate() - 1)) {
    if (date.getUTCDay() !== 0 && date.getUTCDay() !== 6) days.push(date.toISOString().slice(0, 10));
  }
  return days;
}

// 해당 날짜의 USD 매매기준율을 조회한다.
export async function fetchKoreaEximRate(day: string, key: string, signal: AbortSignal): Promise<Observation | null> {
  // 1. 날짜와 키를 넣어 API 호출
  const url = new URL(endpoint);
  url.search = new URLSearchParams({ authkey: key, searchdate: day.replaceAll("-", ""), data: "AP01" }).toString();
  const response = await fetch(url, { cache: "no-store", signal });
  if (!response.ok) throw new MarketDataError("한국수출입은행 환율을 조회하지 못했습니다.");
  const rows: unknown = await response.json();
  if (!Array.isArray(rows)) throw new MarketDataError("한국수출입은행 환율 응답 형식이 올바르지 않습니다.");
  if (!rows.length) return null;

  // 2. 인증 및 호출 한도 검사
  const status = Number(rows[0]?.result);
  if (status === 3) throw new MarketDataError("한국수출입은행 환율 API 인증키를 확인해 주세요.");
  if (status === 4) throw new MarketDataError("한국수출입은행 환율 API 호출 한도에 도달했습니다.");
  // 3. 달러 매매기준율 추출
  const dollar = rows.find((row) => Number(row?.result) === 1 && row?.cur_unit === "USD");
  const value = Number(String(dollar?.deal_bas_r ?? "").replaceAll(",", ""));
  if (!Number.isFinite(value) || value <= 0) {
    throw new MarketDataError("한국수출입은행 응답에서 달러 매매기준율을 확인하지 못했습니다.");
  }
  return { date: day, value };
}
