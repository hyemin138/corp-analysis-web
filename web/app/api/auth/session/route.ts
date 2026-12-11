import { checkReportSession } from "@/lib/auth/report-session";

export const dynamic = "force-dynamic";

// 복귀 시 인증 유효성만 확인한다. 사용자 정보나 보고서를 응답에 포함하지 않는다.
export async function GET() {
  const result = await checkReportSession();
  return new Response(null, { status: result.status, headers: { ...result.headers, 'Cache-Control': 'private, no-store' } });
}
