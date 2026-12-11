import { checkReportSession } from "@/lib/auth/report-session";
import { readReportAssets } from "@/lib/dashboard-report";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET(request: Request) {
  const session = await checkReportSession();
  if (session.status !== 204) {
    const status = session.status;
    const message = status === 401 ? 'PDF를 열려면 다시 로그인해 주세요.' : status === 403 ? '이 PDF에 접근할 권한이 없습니다.' : status === 429 ? '인증 요청이 잠시 제한됐습니다. 잠시 후 다시 시도해 주세요.' : '인증 서버에 연결하지 못했습니다. 로그인 상태를 바꾸지 않고 다시 시도해 주세요.';
    const html = request.headers.get('accept')?.includes('text/html');
    return new Response(html ? `<!doctype html><html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>PDF 접근 안내</title><style>body{font:18px/1.7 system-ui,sans-serif;max-width:680px;margin:12vh auto;padding:24px;color:#172b49}a{display:inline-block;margin:12px 20px 0 0;color:#9b172a}</style><h1>PDF 접근 안내</h1><p role="alert">${message}</p>${status === 401 ? '<a href="/auth/login?next=/protected/a">다시 로그인하고 보고서로 돌아가기</a>' : ''}<a href="/api/dashboard-report/pdf">다시 시도</a><a href="/protected/a">보고서로 돌아가기</a></html>` : JSON.stringify({ error: status === 401 ? 'AUTH_REQUIRED' : status === 403 ? 'FORBIDDEN' : status === 429 ? 'AUTH_RATE_LIMITED' : 'AUTH_UNAVAILABLE', message }), {
      status, headers: { ...session.headers, 'Cache-Control': 'no-store', 'Content-Type': html ? 'text/html; charset=utf-8' : 'application/json; charset=utf-8', 'X-Content-Type-Options': 'nosniff', 'Content-Security-Policy': "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'self'" },
    });
  }
  const { pdf } = await readReportAssets();
  return new Response(new Uint8Array(pdf), { headers: {
    "Content-Type": "application/pdf",
    "Cache-Control": "private, no-store",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
    "Content-Security-Policy": "frame-ancestors 'self'",
    "Referrer-Policy": "same-origin",
  } });
}
