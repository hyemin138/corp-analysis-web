"use client";

import { Component, useEffect, useState, type ReactNode } from "react";
import type { MarketSeries } from "@/lib/market-data/types";

export const preloadMarketChart = () => import("./market-chart");

class ChartBoundary extends Component<{ children: ReactNode }, { failed: boolean }> {
  state = { failed: false };
  static getDerivedStateFromError() { return { failed: true }; }
  render() {
    if (this.state.failed) return <div className="flex h-64 flex-col items-center justify-center gap-3 text-sm" role="alert">
      <p>차트를 불러오지 못했습니다.</p>
      <button type="button" className="rounded-lg border px-3 py-2" onClick={() => window.location.reload()}>새로고침</button>
    </div>;
    return this.props.children;
  }
}

export function DeferredMarketChart(props: { series: MarketSeries[]; days: number; weekly?: boolean }) {
  const [Chart, setChart] = useState<typeof import("./market-chart").MarketChart | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let active = true;
    void preloadMarketChart().then((module) => { if (active) setChart(() => module.MarketChart); })
      .catch(() => { if (active) setFailed(true); });
    return () => { active = false; };
  }, []);
  if (failed) return <div className="flex h-64 flex-col items-center justify-center gap-3 text-sm" role="alert">
    <p>차트를 불러오지 못했습니다.</p>
    <button type="button" className="rounded-lg border px-3 py-2" onClick={() => window.location.reload()}>새로고침</button>
  </div>;
  return <ChartBoundary>{Chart ? <Chart {...props} /> : <div className="flex h-64 items-center justify-center text-sm text-muted-foreground" role="status">차트를 불러오는 중입니다.</div>}</ChartBoundary>;
}
