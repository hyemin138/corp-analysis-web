/* KCCI 해상운임 수집 및 기존 자료 대체 표시
 * 입력: KOBC 운임 표, kcci-snapshot.json
 * 출력: 운임 시계열과 안내
 * 주의: 갱신 실패 시 기존 자료의 기준일을 표시한다.
 */
import snapshot from "./kcci-snapshot.json";
import { historyStart, MarketDataError } from "./server";
import type { MarketData, MarketSeries, Observation } from "./types";

export const KCCI_SOURCE = "한국해양진흥공사 (KOBC)";
const timeseriesUrl = "https://kobc.or.kr/ebz/shippinginfo/timeseries/gridList.do?mId=0304000000";
const routeDefinitions = [
  { id: "KCCI", label: "KCCI 종합지수", unit: "pt" },
  { id: "KUWI", label: "부산 → 미주 서안", unit: "USD/FEU" },
  { id: "KUEI", label: "부산 → 미주 동안", unit: "USD/FEU" },
  { id: "KNEI", label: "부산 → 유럽", unit: "USD/FEU" },
];
let lastSeries: MarketSeries[] = snapshot;

// HTML 셀의 태그와 공백을 정리한다.
function cellText(html: string) {
  return html.replace(/<[^>]+>/g, "").replace(/&nbsp;/gi, " ").trim();
}

// 운임 표의 날짜와 항로별 관측값을 추출한다.
function parseTable(table: string): MarketSeries[] {
  // 1. HTML 표의 날짜 및 지표 열 식별
  const head = table.match(/<thead\b[^>]*>([\s\S]*?)<\/thead>/i)?.[1] ?? "";
  const body = table.match(/<tbody\b[^>]*>([\s\S]*?)<\/tbody>/i)?.[1] ?? "";
  const headings = [...head.matchAll(/<th\b[^>]*>([\s\S]*?)<\/th>/gi)].map(([tag, content]) => ({
    label: cellText(content),
    grouped: /\bcolspan\s*=/i.test(tag),
  })).filter(({ grouped }) => !grouped).map(({ label }) => label.toUpperCase());
  const dateColumn = headings.indexOf("DATE");
  const columns = routeDefinitions.map(({ id }) => headings.indexOf(id));
  if (dateColumn < 0 || columns.includes(-1)) return [];

  // 2. 관측값 추출 및 날짜별 중복 제거
  const readings = routeDefinitions.map(() => new Map<string, Observation>());
  for (const [, row] of body.matchAll(/<tr\b[^>]*>([\s\S]*?)<\/tr>/gi)) {
    const cells = [...row.matchAll(/<t[dh]\b[^>]*>([\s\S]*?)<\/t[dh]>/gi)].map(([, cell]) => cellText(cell));
    const date = cells[dateColumn];
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date ?? "")) continue;
    columns.forEach((column, index) => {
      const raw = cells[column]?.replaceAll(",", "");
      if (!raw || !/^\d+(?:\.\d+)?$/.test(raw)) return;
      const value = Number(raw);
      if (Number.isFinite(value)) readings[index].set(date, { date, value });
    });
  }

  // 3. 지표별 시계열 정렬
  const series = routeDefinitions.map((route, index) => ({
    ...route,
    observations: [...readings[index].values()].sort((a, b) => a.date.localeCompare(b.date)),
  }));
  return series.every(({ observations }) => observations.length >= 2) ? series : [];
}

// 공식 HTML에서 운임 시계열이 있는 표를 찾는다.
export function parseKcciHistory(html: string): MarketSeries[] {
  for (const [table] of html.matchAll(/<table\b[^>]*>[\s\S]*?<\/table>/gi)) {
    const series = parseTable(table);
    if (series.length) return series;
  }
  throw new MarketDataError("한국해양진흥공사 운임 표에서 시계열을 읽지 못했습니다.");
}

// 공식 운임을 조회하고 실패 시 확보된 자료를 반환한다.
export async function loadKcciHistory(): Promise<MarketData> {
  // 1. 조회 기간과 요청 URL 설정
  const end = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Seoul", year: "numeric", month: "2-digit", day: "2-digit",
  }).format(new Date());
  const url = new URL(timeseriesUrl);
  url.searchParams.set("sDay", historyStart());
  url.searchParams.set("eDay", end);

  // 2. 공식 자료 조회 및 최신성 확인
  try {
    const response = await fetch(url, { cache: "no-store", signal: AbortSignal.timeout(12000) });
    if (!response.ok) throw new MarketDataError("한국해양진흥공사 운임 자료를 불러오지 못했습니다.");
    const live = parseKcciHistory(await response.text());
    const latest = live[0].observations.at(-1)!.date;
    const cachedDate = lastSeries[0].observations.at(-1)!.date;
    if (latest < cachedDate) throw new MarketDataError("공식 페이지의 최신 운임 기준일이 이전 조회보다 오래되었습니다.");
    lastSeries = live;
    return { series: live };
  // 3. 조회 실패 시 확보 자료 사용
  } catch {
    const lastDate = lastSeries[0].observations.at(-1)!.date;
    return {
      series: lastSeries,
      notice: `공식 자료를 갱신하지 못해 확보된 자료(최신 기준일 ${lastDate})를 표시합니다.`,
    };
  }
}
