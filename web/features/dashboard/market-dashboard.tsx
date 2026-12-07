/* 경영진 시장 대시보드
 * 입력: /api/market 하위 API
 * 출력: 유가, 환율, 운임 패널
 * 주의: 요청 취소와 재조회 타이머를 정리한다.
 */
"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import { MarketPanel } from "@/components/dashboard/market-panel";
import type { MarketResponse } from "@/lib/market-data/types";

const panels = [
  {
    key: "oil", title: "국제유가", source: "미국 에너지정보청 (EIA)",
    sourceUrl: "https://www.eia.gov/opendata/browser/petroleum/pri/spt",
  },
  {
    key: "exchange-rates", title: "원/달러 환율", source: "한국수출입은행",
    sourceUrl: "https://www.data.go.kr/data/3068846/openapi.do",
  },
  {
    key: "freight", title: "부산발 해상운임", source: "한국해양진흥공사 (KOBC)",
    sourceUrl: "https://kobc.or.kr/ebz/shippinginfo/timeseries/gridList.do?mId=0304000000",
  },
] as const;

// 시장 API 조회 상태를 관리하고 패널에 전달한다.
function MarketSection({ panel }: { panel: typeof panels[number] }) {
  const [request, setRequest] = useState(0);
  const [data, setData] = useState<Extract<MarketResponse, { success: true }>>();
  const [result, setResult] = useState({ request: -1, error: null as string | null });

  useEffect(() => {
    // 1. 조회 요청과 타이머 준비
    const controller = new AbortController();
    let historyTimer: number | undefined;
    // 시장 API를 호출해 관측값과 오류 상태를 갱신한다.
    async function load() {
      try {
        // 2. API 호출 및 응답 검사
        const response = await fetch(`/api/market/${panel.key}`, {
          signal: controller.signal, cache: "no-store",
        });
        if (response.redirected || response.status === 401) {
          throw new Error("세션을 확인할 수 없습니다. 다시 로그인해 주세요.");
        }
        if (!response.headers.get("content-type")?.includes("application/json")) {
          throw new Error("대시보드 서버의 응답을 읽을 수 없습니다.");
        }
        const body: MarketResponse = await response.json();
        if (!body.success) throw new Error(body.error);
        if (!response.ok || !body.data.series.length) {
          throw new Error("표시할 관측값이 없습니다.");
        }
        if (controller.signal.aborted) return;
        // 3. 데이터 갱신 및 과거 자료 추가 조회
        setData(body);
        setResult({ request, error: null });
        if (body.data.historyPending) historyTimer = window.setTimeout(load, 750);
      } catch (error) {
        if (controller.signal.aborted) return;
        setResult({ request, error: error instanceof Error ? error.message : "데이터 조회에 실패했습니다." });
      }
    }
    void load();
    return () => {
      controller.abort();
      window.clearTimeout(historyTimer);
    };
  }, [panel.key, request]);

  useEffect(() => {
    // 4. 30분 주기 자동 갱신
    const timer = window.setInterval(() => setRequest((current) => current + 1), 30 * 60 * 1000);
    return () => window.clearInterval(timer);
  }, []);

  const partialOil = panel.key === "oil" && data?.data.series.length === 1
    ? "EIA에서 유종 한 가지의 관측값만 확인됐습니다."
    : null;

  return <MarketPanel title={panel.title} series={data?.data.series ?? []}
    isExchange={panel.key === "exchange-rates"} isFreight={panel.key === "freight"} historyPending={data?.data.historyPending} notice={data?.data.notice}
    source={data?.source ?? panel.source} sourceUrl={panel.sourceUrl} fetchedAt={data?.fetchedAt}
    loading={result.request !== request} error={result.request === request ? result.error ?? partialOil : null}
    refresh={() => setRequest((current) => current + 1)} />;
}

// 유가, 환율, 운임 패널을 배치한다.
export function MarketDashboard() {
  return (
    <div className="boost-market w-full min-w-0">
      <header className="boost-hero">
        <div className="boost-hero-copy">
        <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">태웅로직스 경영진 대시보드</h1>
        <p className="mt-2 text-sm text-muted-foreground">
          국제유가, 원/달러 환율, 부산발 해상운임의 최신 공표값을 확인합니다.
        </p>
        </div>
        <Image className="boost-hero-art" src="/login/user.webp" alt="" width={1200} height={1200} sizes="(max-width: 760px) 240px, 360px" priority />
      </header>
      <div className="boost-market-grid grid min-w-0 gap-5 lg:grid-cols-2">
        {panels.map((panel) => (
          <div key={panel.key} className={panel.key === "freight" ? "lg:col-span-2" : "min-w-0"}>
            <MarketSection panel={panel} />
          </div>
        ))}
      </div>
    </div>
  );
}
