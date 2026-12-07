"use client";

import { useCallback, useEffect, useRef } from "react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import { reportDestination, reportHash, reportTitles, type ReportPart } from "@/lib/report-navigation";

// 분석 전용 공유 레이아웃에서 한 문서를 유지한다. HTTP 캐시나 계정 데이터 캐시는 만들지 않는다.
export function EmbeddedReport() {
  const pathname = usePathname();
  const searchParams = useSearchParams();
  const router = useRouter();
  const part = pathname.slice(-1).toUpperCase() as ReportPart;
  const anchors = searchParams.getAll("reportHash");
  const hash = reportHash(part, anchors.length === 1 ? anchors[0] : null);
  const frame = useRef<HTMLIFrameElement>(null);
  const loaded = useRef(false);
  const initialSrc = useRef("/api/dashboard-report#" + encodeURIComponent(hash));

  const synchronize = useCallback(() => {
    const target = frame.current?.contentWindow;
    if (!loaded.current || !target) return;
    const expected = "#" + encodeURIComponent(hash);
    if (target.location.hash !== expected) {
      // replace는 iframe 전용 뒤로가기 항목을 추가하지 않는다.
      target.location.replace("/api/dashboard-report" + expected);
    }
  }, [hash]);

  useEffect(synchronize, [synchronize]);

  useEffect(() => {
    function onNavigation(event: MessageEvent) {
      if (event.origin !== window.location.origin || event.source !== frame.current?.contentWindow) return;
      if (event.data?.type !== "tw:report-navigation") return;
      const destination = reportDestination(event.data.hash);
      if (!destination || destination === window.location.pathname + window.location.search) return;
      // iframe 자체 해시 이동은 이미 브라우저 이력에 있으므로 현재 항목을 맞춘다.
      if (event.data.replace === true) router.replace(destination, { scroll: false });
      else router.push(destination, { scroll: false });
    }
    window.addEventListener("message", onNavigation);
    return () => window.removeEventListener("message", onNavigation);
  }, [router]);

  return <iframe
    ref={frame}
    title={reportTitles[part]}
    src={initialSrc.current}
    onLoad={() => { loaded.current = true; synchronize(); }}
    className="boost-report-frame block w-full min-w-0 border-0"
    style={{ height: "max(560px, calc(100dvh - 105px))", background: "#fcf5f3" }}
  />;
}
