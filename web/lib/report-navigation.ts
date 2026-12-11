export type ReportPart = "A" | "B" | "C" | "D";

export const reportTitles: Record<ReportPart, string> = {
  A: "A. 재무진단", B: "B. 고객산업", C: "C. 외부시장", D: "D. 경영전략 및 실행방안",
};
const cRoutes = new Set(["market", "context", "compare", "forecast", "cross", "conclusion"]);

// 기존 페이지의 앵커 허용 범위를 유지한다.
export function reportHash(part: ReportPart, requested?: string | null) {
  if (typeof requested !== "string" || requested.length > 200) return part;
  if (requested === part) return part;
  if (part === "C" && cRoutes.has(requested)) return requested;
  if (part !== "C" && requested.startsWith(part + "/") && /^[A-D]\/[-\w]+$/.test(requested)) return requested;
  return part;
}

export function reportDestination(hash: unknown) {
  if (typeof hash !== "string" || hash.length > 200) return null;
  const part = (cRoutes.has(hash) ? "C" : hash.split("/")[0]) as ReportPart;
  if (!Object.hasOwn(reportTitles, part) || reportHash(part, hash) !== hash) return null;
  return "/protected/" + part.toLowerCase() + (hash === part ? "" : "?reportHash=" + encodeURIComponent(hash));
}
