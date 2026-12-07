/* WTI 및 브렌트유 관측값 수집
 * 입력: EIA API, 공식 현물가격 HTML 표
 * 출력: 유종별 시계열과 안내
 * 주의: 원자료의 음수 유가도 유지한다.
 */
import { historyStart, MarketDataError } from "./server";
import type { MarketData, MarketSeries } from "./types";

export const OIL_SOURCE = "미국 에너지정보청 (EIA)";
const OIL_SERIES = [
  { id: "RWTC", label: "WTI" },
  { id: "RBRTE", label: "브렌트유" },
];

// EIA 응답을 유종별 관측 시계열로 정규화한다.
export function normalizeOilRows(rows: unknown): MarketSeries[] {
  if (!Array.isArray(rows)) throw new MarketDataError("EIA 응답 형식을 확인할 수 없습니다.");

  return OIL_SERIES.flatMap(({ id, label }) => {
    const byDate = new Map<string, number>();
    for (const row of rows) {
      if (row?.series !== id || typeof row.period !== "string" ||
          !/^\d{4}-\d{2}-\d{2}$/.test(row.period)) continue;
      if (typeof row.value !== "number" &&
          (typeof row.value !== "string" || !row.value.trim())) continue;
      const value = Number(row.value);
      // WTI 현물가격의 과거 음수 관측값도 원자료대로 유지한다.
      if (Number.isFinite(value)) byDate.set(row.period, value);
    }
    const observations = [...byDate].sort(([a], [b]) => a.localeCompare(b))
      .map(([date, value]) => ({ date, value }));
    return observations.length ? [{ id, label, unit: "USD/배럴", observations }] : [];
  });
}

// EIA API에서 유가 관측값을 수집한다.
async function loadEiaApi(): Promise<MarketSeries[]> {
  const key = process.env.EIA_API_KEY?.trim();
  if (!key || key === "REPLACE_WITH_YOUR_EIA_API_KEY") {
    throw new MarketDataError("유가 조회에 필요한 서버 환경변수 EIA_API_KEY가 설정되지 않았습니다.", 503);
  }

  const url = new URL("https://api.eia.gov/v2/petroleum/pri/spt/data/");
  url.search = new URLSearchParams({
    api_key: key, frequency: "daily", "data[0]": "value", start: historyStart(),
    "sort[0][column]": "period", "sort[0][direction]": "desc", length: "1600",
  }).toString();
  for (const { id } of OIL_SERIES) url.searchParams.append("facets[series][]", id);
  const response = await fetch(url, {
    cache: "no-store", signal: AbortSignal.timeout(8000),
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    if ([401, 403].includes(response.status)) throw new MarketDataError("EIA API 키를 확인해 주세요.");
    if (response.status === 429) throw new MarketDataError("EIA API 호출 한도에 도달했습니다.");
    throw new MarketDataError("EIA API에서 유가를 가져오지 못했습니다.");
  }

  const payload = await response.json();
  const series = normalizeOilRows(payload?.response?.data);
  if (!series.length) throw new MarketDataError("EIA에서 표시할 유가 관측값을 반환하지 않았습니다.");
  return series;
}

const months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

// 공식 현물가격 HTML 표를 일별 유가로 변환한다.
export function parseEiaOilHistory(html: string, id: string, start: string): MarketSeries[] {
  const table = html.match(/<table\s+SUMMARY=['"][^'"]*Spot Price[^'"]*['"][^>]*>([\s\S]*?)<\/table>/i)?.[1] ?? "";
  const rows = [];
  for (const [, row] of table.matchAll(/<tr\b[^>]*>([\s\S]*?)<\/tr>/gi)) {
    const cells = [...row.matchAll(/<td\b[^>]*>([\s\S]*?)<\/td>/gi)]
      .map(([, cell]) => cell.replace(/&nbsp;/gi, " ").trim());
    const week = /^(\d{4}) ([A-Za-z]{3})-\s*(\d{1,2}) to /.exec(cells[0] ?? "");
    if (cells.length !== 6 || !week) continue;
    const month = months.indexOf(week[2]);
    if (month === -1) continue;
    const date = new Date(Date.UTC(Number(week[1]), month, Number(week[3])));
    for (const raw of cells.slice(1)) {
      const period = date.toISOString().slice(0, 10);
      if (period >= start && /^-?\d+(?:\.\d+)?$/.test(raw)) rows.push({ series: id, period, value: raw });
      date.setUTCDate(date.getUTCDate() + 1);
    }
  }
  return normalizeOilRows(rows);
}

// API 유가를 조회하고 부족한 유종은 공식 표에서 보완한다.
export async function loadOil(): Promise<MarketData> {
  // 1. EIA API 우선 조회
  let primary: MarketSeries[] = [];
  let notice: string;
  try {
    primary = await loadEiaApi();
    if (primary.length === OIL_SERIES.length) return { series: primary };
    notice = "EIA API에서 일부 유종을 찾지 못했습니다.";
  } catch (error) {
    notice = error instanceof MarketDataError ? error.message : "EIA API에 연결하지 못했습니다.";
  }

  const start = historyStart();
  // 2. 누락 유종을 공식 HTML 표에서 보완
  const missing = OIL_SERIES.filter(({ id }) => !primary.some((item) => item.id === id));
  const fallback = await Promise.allSettled(missing.map(async ({ id }) => {
    const response = await fetch(`https://www.eia.gov/dnav/pet/hist/${id}D.htm`, {
      cache: "no-store", signal: AbortSignal.timeout(12000),
    });
    if (!response.ok) return [];
    return parseEiaOilHistory(await response.text(), id, start);
  }));
  // 3. 확보된 시계열과 조회 안내 반환
  const restored = fallback.flatMap((result) => result.status === "fulfilled" ? result.value : []);
  const series = [...primary, ...restored];
  if (!series.length) {
    throw new MarketDataError(`${notice} EIA 공식 현물가격 표에서도 유가를 가져오지 못했습니다.`);
  }
  return {
    series: OIL_SERIES.flatMap(({ id }) => series.filter((item) => item.id === id)),
    notice: restored.length ? `${notice} EIA 공식 현물가격 표에서 확보한 자료를 표시합니다.` : notice,
  };
}
