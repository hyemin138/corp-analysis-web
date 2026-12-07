/* 인증된 사용자에게 ABCD HTML 제공
 * 입력: features/dashboard/report/report.html, 로그인 세션
 * 출력: HTML HTTP 응답
 * 주의: 인증과 동일 출처 iframe 제한을 유지한다.
 */
import { readFile } from "node:fs/promises";
import path from "node:path";
import { getSession } from "@/lib/auth/session";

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
  const report = await readFile(
    path.join(process.cwd(), "features/dashboard/report/report.html")
  );
  // 3. 보안 헤더와 HTML 응답 반환
  return new Response(new Uint8Array(report), {
    headers: {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "private, no-store",
      "X-Frame-Options": "SAMEORIGIN",
      "Content-Security-Policy": "frame-ancestors 'self'",
      "Referrer-Policy": "same-origin",
    },
  });
}
