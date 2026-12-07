/* 시장 시계열 선 그래프
 * 입력: MarketSeries, 조회 기간
 * 출력: Recharts 그래프
 * 주의: 일별과 주간 관측값을 구분한다.
 */
"use client";

import {
  CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from "recharts";
import type { MarketSeries } from "@/lib/market-data/types";

const colors: Record<string, string> = {
  RWTC: "#2563eb", RBRTE: "#0d9488", EXIM_USDKRW: "#7c3aed",
  KCCI: "#1d4ed8", KUWI: "#2563eb", KUEI: "#0d9488", KNEI: "#b45309",
};

// 조회 기간의 관측값을 날짜별로 정렬하여 차트를 그린다.
export function MarketChart({ series, days, weekly = false }: { series: MarketSeries[]; days: number; weekly?: boolean }) {
  // 1. 조회 기간 기준일 설정
  const latestDate = series.map(({ observations }) => observations.at(-1)!.date).sort().at(-1)!;
  const cutoff = new Date(latestDate);
  cutoff.setUTCDate(cutoff.getUTCDate() - days);
  const start = cutoff.toISOString().slice(0, 10);
  // 2. 날짜별 지표 관측값 결합
  const rows = new Map<string, Record<string, string | number>>();
  for (const { id, observations } of series) {
    for (const { date, value } of observations) {
      if (date < start) continue;
      const row = rows.get(date) ?? { date };
      row[id] = value;
      rows.set(date, row);
    }
  }
  const chartData = [...rows.values()].sort((a, b) => String(a.date).localeCompare(String(b.date)));

  // 3. 시계열 그래프 표시
  return (
    <div className="h-64 min-w-0" aria-label={`최근 ${days}일 ${weekly ? "주간" : "일별"} 관측값 차트`}>
      <ResponsiveContainer width="100%" height="100%" minWidth={0}>
        <LineChart data={chartData} margin={{ top: 12, right: 16, left: 2, bottom: 4 }}>
          <CartesianGrid vertical={false} strokeDasharray="3 4" stroke="hsl(var(--border))" />
          <XAxis dataKey="date" tickFormatter={(date: string) => date.slice(5).replace("-", ".")}
            minTickGap={28} tick={{ fontSize: 11 }} />
          <YAxis domain={["auto", "auto"]} width={52} tick={{ fontSize: 11 }} />
          <Tooltip formatter={(value) => `${Number(value).toLocaleString("ko-KR", { maximumFractionDigits: 2 })} ${series[0].unit}`}
            contentStyle={{ background: "hsl(var(--popover))", color: "hsl(var(--popover-foreground))", borderColor: "hsl(var(--border))" }}
            itemStyle={{ color: "hsl(var(--popover-foreground))" }} />
          <Legend />
          {series.map(({ id, label }) => (
            <Line key={id} dataKey={id} name={label} stroke={colors[id]} strokeWidth={2}
              dot={chartData.length < 2} isAnimationActive={false} />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
