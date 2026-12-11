/* 인증된 사용자에게 ABCD HTML 제공
 * 입력: features/dashboard/report/report.html, 로그인 세션
 * 출력: HTML HTTP 응답
 * 주의: 인증과 동일 출처 iframe 제한을 유지한다.
 */
import { getSession } from "@/lib/auth/session";
import { readReportAssets } from "@/lib/dashboard-report";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

// 인증된 사용자에게 ABCD HTML 제공 요청을 처리한다.
export async function GET() {
  // 1. 보고서 접근 권한 확인
  const session = await getSession();
  if (!session) {
    return new Response("Unauthorized", { status: 401, headers: { "Cache-Control": "no-store" } });
  }

  // 2. HTML 파일 읽기
  const { html } = await readReportAssets();
  // 3. 보안 헤더와 HTML 응답 반환
  return new Response(html, {
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "private, no-store",
      "X-Frame-Options": "SAMEORIGIN",
      "Content-Security-Policy": "frame-ancestors 'self'",
      "Referrer-Policy": "same-origin",
    },
  });
}
