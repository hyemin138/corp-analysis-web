"use client";

import { useCallback, useEffect, useRef, useState } from "react";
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
  const [recovery, setRecovery] = useState(0);

  const synchronize = useCallback((recoverOnFailure = true) => {
    const target = frame.current?.contentWindow;
    if (!loaded.current || !target) return;
    const expected = "#" + encodeURIComponent(hash);
    try {
      // HTTP 오류 문서나 브라우저 네트워크 오류 화면에는 보고서가 없다.
      const reportDocument = target.document;
      if (!reportDocument.getElementById("tgl-page-A") || !reportDocument.getElementById("tgl-research-pdf-init")) throw new Error("Report unavailable");
      if (target.location.hash !== expected) {
        // replace는 iframe 전용 뒤로가기 항목을 추가하지 않는다.
        target.location.replace("/api/dashboard-report" + expected);
      }
    } catch {
      // 오류 화면은 다른 출처일 수 있다. 다음 이동에서만 다시 요청하며 자동 재시도하지 않는다.
      if (recoverOnFailure) {
        loaded.current = false;
        initialSrc.current = "/api/dashboard-report" + expected;
        setRecovery((current) => current + 1);
      }
    }
  }, [hash]);

  useEffect(() => synchronize(), [synchronize]);

  useEffect(() => {
    let pending: AbortController | null = null;
    function verifySession() {
      if (pending || document.hidden) return;
      const controller = new AbortController();
      pending = controller;
      const timer = window.setTimeout(() => controller.abort(), 5000);
      // 화면을 갱신하지 않고 인증 유효성만 확인한다. 네트워크 장애는 세션 만료와 구별한다.
      void fetch("/api/auth/session", {
        cache: "no-store", credentials: "same-origin", signal: controller.signal,
      }).then((response) => {
        if (!controller.signal.aborted && response.status === 401) window.location.replace("/auth/login");
      }).catch(() => {
        // 오프라인·요청 실패 시 현재 보고서와 입력을 유지한다. 다음 복귀에서 다시 확인한다.
      }).finally(() => {
        window.clearTimeout(timer);
        if (pending === controller) pending = null;
      });
    }
    function onVisibility() { if (!document.hidden) verifySession(); }
    window.addEventListener("popstate", verifySession);
    window.addEventListener("focus", verifySession);
    document.addEventListener("visibilitychange", onVisibility);
    return () => {
      pending?.abort();
      window.removeEventListener("popstate", verifySession);
      window.removeEventListener("focus", verifySession);
      document.removeEventListener("visibilitychange", onVisibility);
    };
  }, []);

  useEffect(() => {
    function onNavigation(event: MessageEvent) {
      if (event.origin !== window.location.origin || event.source !== frame.current?.contentWindow) return;
      if (event.data?.type !== "tw:report-navigation") return;
      const destination = reportDestination(event.data.hash);
      if (!destination || destination === window.location.pathname + window.location.search) return;
      if (destination.split("?")[0] === window.location.pathname) {
        // 같은 분석의 섹션 이동은 서버 요청 없이 Next의 URL 상태만 동기화한다.
        if (event.data.replace === true) window.history.replaceState(null, "", destination);
        else window.history.pushState(null, "", destination);
        return;
      }
      // iframe 자체 해시 이동은 이미 브라우저 이력에 있으므로 현재 항목을 맞춘다.
      if (event.data.replace === true) router.replace(destination, { scroll: false });
      else router.push(destination, { scroll: false });
    }
    window.addEventListener("message", onNavigation);
    return () => window.removeEventListener("message", onNavigation);
  }, [router]);

  return <iframe
    key={recovery}
    ref={frame}
    title={reportTitles[part]}
    src={initialSrc.current}
    onLoad={(event) => {
      if (event.currentTarget !== frame.current) return;
      loaded.current = true;
      synchronize(false);
    }}
    className="boost-report-frame block w-full min-w-0 border-0"
    style={{ height: "max(560px, calc(100dvh - 105px))", background: "#fcf5f3" }}
  />;
}
