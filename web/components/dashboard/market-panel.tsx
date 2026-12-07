/* 시장 지표 카드와 관측값 조회 패널
 * 입력: 시장 시계열, 출처, 조회 상태
 * 출력: KPI, 차트, 표, CSV
 * 주의: 누락 관측값을 0으로 대체하지 않는다.
 */
"use client";

import { Download, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import type { MarketSeries } from "@/lib/market-data/types";
import { DeferredMarketChart, preloadMarketChart } from "./market-chart-loader";

const ranges = [
  { label: "1개월", days: 30 }, { label: "3개월", days: 90 },
  { label: "6개월", days: 180 }, { label: "1년", days: 365 },
];
const fmt = new Intl.NumberFormat("ko-KR", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

// 여러 지표의 관측값을 날짜별로 정렬한다.
function alignedRows(series: MarketSeries[]) {
  const rows = new Map<string, Map<string, number>>();
  for (const { id, observations } of series) {
    for (const { date, value } of observations) {
      const values = rows.get(date) ?? new Map<string, number>();
      values.set(id, value);
      rows.set(date, values);
    }
  }
  return [...rows].sort(([a], [b]) => b.localeCompare(a));
}

// 관측값과 출처를 CSV로 내려받는다.
function downloadCsv(series: MarketSeries[], source: string) {
  const rows = alignedRows(series);
  const csv = [
    ["date", ...series.map(({ id, unit }) => `${id} (${unit})`), "source"].join(","),
    ...rows.map(([date, values]) => [date, ...series.map(({ id }) => values.get(id) ?? ""), source].join(",")),
  ].join("\r\n");
  const url = URL.createObjectURL(new Blob(["\uFEFF", csv], { type: "text/csv;charset=utf-8" }));
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = `market-${series.map(({ id }) => id).join("-")}-${rows[0][0]}.csv`;
  document.body.append(anchor);
  anchor.click();
  anchor.remove();
  window.setTimeout(() => URL.revokeObjectURL(url), 1000);
}

// 시장 지표와 기간 선택, 그래프, 표를 표시한다.
export function MarketPanel({ title, series, source, fetchedAt, sourceUrl, loading, error, refresh,
  isExchange, isFreight, historyPending, notice }: {
  title: string; series: MarketSeries[]; source: string; fetchedAt?: string; sourceUrl: string;
  loading: boolean; error: string | null; refresh: () => void;
  isExchange: boolean; isFreight: boolean; historyPending?: boolean; notice?: string;
}) {
  // 1. 조회 기간과 운임 지표 선택 상태 관리
  const [days, setDays] = useState(90);
  const [showComposite, setShowComposite] = useState(false);
  // 인증된 메인에서만 데이터 조회와 차트 모듈 로딩을 겹친다.
  useEffect(() => { void preloadMarketChart().catch(() => {}); }, []);
  const chartSeries = isFreight ? series.filter(({ id }) => (id === "KCCI") === showComposite) : series;
  const dateLabel = isExchange ? "고시 기준일" : isFreight ? "공표 기준일" : "관측일";
  const changeLabel = isFreight ? "전주 대비" : "직전 관측일 대비";
  // 2. 관측일과 표시 기간 계산
  const rows = alignedRows(series);
  const latestDate = rows[0]?.[0];
  const cutoff = latestDate ? new Date(latestDate) : null;
  cutoff?.setUTCDate(cutoff.getUTCDate() - days);
  const start = cutoff?.toISOString().slice(0, 10);
  const sameDate = rows.find(([, values]) => values.has("RWTC") && values.has("RBRTE"));
  // 3. 조회 상태와 지표 표시 준비
  const loaded = series.length > 0;

  return (
    <section className="boost-market-panel min-w-0 overflow-hidden rounded-2xl border bg-card p-4 shadow-sm sm:p-6">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 className="text-xl font-semibold">{title}</h2>
          <p className="mt-1 text-sm text-muted-foreground">{isFreight ? "KCCI · 주간 공표 · FEU = 40피트 컨테이너 1개" : isExchange ? "영업일별 매매기준율" : "일별 관측값"}</p>
        </div>
        <button type="button" onClick={refresh} disabled={loading}
          className="inline-flex shrink-0 items-center gap-2 rounded-lg border px-3 py-2 text-sm hover:bg-accent disabled:opacity-50">
          <RefreshCw size={15} aria-hidden="true" /> 새로고침
        </button>
      </div>

      {loading && <p role="status" className="mt-4 text-sm text-muted-foreground">공표 데이터를 확인하는 중입니다.</p>}
      {error && (
        <p role="alert" className="mt-4 rounded-lg border border-amber-600/40 bg-amber-500/10 p-3 text-sm">
          {error} {loaded && "마지막으로 조회한 관측값을 표시합니다."}
        </p>
      )}
      {notice && (
        <p role="status" className="mt-4 rounded-lg border p-3 text-sm text-muted-foreground">{notice}</p>
      )}
      {historyPending && !error && (
        <p role="status" className="mt-4 text-sm text-muted-foreground">이전 환율을 최근 날짜부터 불러오는 중입니다.</p>
      )}
      {loaded && (
        <>
          <div className={`mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2 ${isFreight ? "xl:grid-cols-4" : ""}`}>
            {series.map(({ id, label, unit, observations }) => {
              const latest = observations.at(-1)!;
              const previous = observations.at(-2);
              const pct = previous && previous.value > 0 ? (latest.value / previous.value - 1) * 100 : null;
              const first = start && observations.find(({ date }) => date >= start);
              const periodPct = !historyPending && !(isExchange && notice) && first && first.date !== latest.date && first.value > 0
                ? (latest.value / first.value - 1) * 100 : null;
              return (
                <div key={id} className="boost-metric min-w-0 rounded-xl border bg-muted/35 p-4">
                  <div className="text-sm font-medium">{label}</div>
                  <div className="mt-2 text-2xl font-semibold tabular-nums">
                    {fmt.format(latest.value)} <span className="text-xs font-normal text-muted-foreground">{unit}</span>
                  </div>
                  <p className="mt-2 text-xs text-muted-foreground">{dateLabel} {latest.date}</p>
                  <p className="mt-1 text-xs text-muted-foreground">
                    {pct === null ? "변동률 산정 불가" : `${changeLabel} ${pct > 0 ? "+" : ""}${fmt.format(pct)}%`}
                  </p>
                  {periodPct !== null && <p className="mt-1 text-xs text-muted-foreground">
                    선택 기간 내 {periodPct > 0 ? "+" : ""}{fmt.format(periodPct)}% ({first && first.date} 기준)
                  </p>}
                </div>
              );
            })}
          </div>
          {sameDate && (
            <p className="mt-4 text-sm">
              브렌트유 − WTI <strong>{fmt.format(sameDate[1].get("RBRTE")! - sameDate[1].get("RWTC")!)} USD/배럴</strong>
              <span className="ml-2 text-xs text-muted-foreground">{sameDate[0]} 공통 관측일</span>
            </p>
          )}
          <div className="mt-6 flex flex-wrap gap-1 rounded-lg bg-muted p-1 w-fit" role="group" aria-label={`${title} 조회 기간`}>
            {ranges.map(({ label, days: range }) => (
              <button key={range} type="button" aria-pressed={days === range}
                onClick={() => setDays(range)}
                className={`rounded-md px-3 py-1.5 text-sm ${days === range ? "bg-background font-medium shadow-sm" : "text-muted-foreground hover:text-foreground"}`}>
                {label}
              </button>
            ))}
          </div>
          {isFreight && (
            <div className="mt-4 flex items-center gap-2 text-sm">
              <label htmlFor="freight-chart-series">그래프 지표</label>
              <select id="freight-chart-series" value={showComposite ? "index" : "routes"}
                onChange={(event) => setShowComposite(event.target.value === "index")}
                className="rounded-lg border bg-background px-2 py-1.5">
                <option value="routes">항로별 운임 (USD/FEU)</option>
                <option value="index">KCCI 종합지수 (pt)</option>
              </select>
            </div>
          )}
          <DeferredMarketChart series={chartSeries} days={days} weekly={isFreight} />
          <div className="mt-4 rounded-lg border p-3">
            <h3 className="text-sm font-medium">최근 관측값</h3>
            <div className="overflow-x-auto">
              <table className="mt-3 w-full text-left text-xs">
                <thead><tr className="border-b"><th scope="col" className="p-2">기준일</th>
                  {series.map(({ id, label }) => <th scope="col" className="p-2 text-right" key={id}>{label}</th>)}
                </tr></thead>
                <tbody>{rows.slice(0, 8).map(([date, values]) => (
                  <tr key={date} className="border-b last:border-0"><td className="whitespace-nowrap p-2">{date}</td>
                    {series.map(({ id }) => <td className="p-2 text-right tabular-nums" key={id}>{values.has(id) ? fmt.format(values.get(id)!) : "—"}</td>)}
                  </tr>
                ))}</tbody>
              </table>
            </div>
          </div>
          <button type="button" onClick={() => downloadCsv(series, source)} disabled={historyPending || Boolean(isExchange && notice)}
            className="mt-3 inline-flex items-center gap-2 rounded-lg border px-3 py-2 text-sm hover:bg-accent disabled:opacity-50">
            <Download size={15} aria-hidden="true" /> 전체 관측값 CSV
          </button>
        </>
      )}
      <div className="mt-4 grid gap-1 text-xs text-muted-foreground">
        {loaded && <a className="w-fit underline underline-offset-2" href={sourceUrl} target="_blank" rel="noreferrer">{source} 원자료</a>}
        {fetchedAt && !(isFreight && notice) && <time dateTime={fetchedAt}>
          수집 {new Intl.DateTimeFormat("ko-KR", { dateStyle: "medium", timeStyle: "short", timeZone: "Asia/Seoul" }).format(new Date(fetchedAt))} (한국시간)
        </time>}
      </div>
    </section>
  );
}
