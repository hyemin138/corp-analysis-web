/* ABCD 분석 HTML 삽입 컴포넌트
 * 입력: 분석 구분, 앵커, /api/dashboard-report
 * 출력: 인증된 iframe 화면
 * 주의: 허용된 앵커만 사용한다.
 */
type ReportPart = "A" | "B" | "C" | "D";

const titles: Record<ReportPart, string> = {
  A: "A. 재무진단",
  B: "B. 고객산업",
  C: "C. 외부시장",
  D: "D. 경영전략 및 실행방안",
};

const cRoutes = new Set(["market", "context", "compare", "forecast", "cross", "conclusion"]);

// 요청한 앵커가 해당 분석 페이지에 허용되는지 검사한다.
function reportHash(part: ReportPart, requested?: string | string[]) {
  if (typeof requested !== "string" || requested.length > 200) return part;
  if (requested === part) return part;
  if (part === "C" && cRoutes.has(requested)) return requested;
  if (part !== "C" && requested.startsWith(part + "/") && /^[A-D]\/[-\w]+$/.test(requested)) {
    return requested;
  }
  return part;
}

// 인증된 보고서 URL을 iframe으로 표시한다.
export function EmbeddedReport({ part, anchor }: { part: ReportPart; anchor?: string | string[] }) {
  const hash = reportHash(part, anchor);
  return (
    <iframe
      key={part + ":" + hash}
      title={titles[part]}
      src={"/api/dashboard-report#" + encodeURIComponent(hash)}
      className="boost-report-frame block w-full min-w-0 border-0"
      style={{ height: "max(560px, calc(100dvh - 105px))", background: "#fcf5f3" }}
    />
  );
}
