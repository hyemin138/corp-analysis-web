/* 요청별 Supabase 세션 갱신
 * 입력: NextRequest, 공개 Supabase 설정
 * 출력: 세션 쿠키를 반영한 NextResponse
 * 주의: 갱신된 쿠키와 응답 객체를 유지한다.
 */
import { createServerClient } from "@supabase/ssr";
import { NextResponse, type NextRequest } from "next/server";
import { hasEnvVars } from "../utils";

// 요청 쿠키를 사용해 Supabase 세션을 갱신한다.
export async function updateSession(request: NextRequest) {
  let supabaseResponse = NextResponse.next({
    request,
  });
  // These two handlers perform getUser and cookie refresh themselves, once per request.
  // Avoid an earlier getClaims refresh clearing cookies on a transient Auth failure.
  if (['/api/auth/session', '/api/dashboard-report/pdf'].includes(request.nextUrl.pathname)) return supabaseResponse;

  // 환경변수가 없으면 세션 갱신을 건너뛴다.
  // 1. Supabase 환경변수 확인
  if (!hasEnvVars) {
    return supabaseResponse;
  }

  // Fluid compute에서는 요청마다 클라이언트를 생성한다.
  // 2. 요청별 클라이언트와 쿠키 연결
  const supabase = createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      cookies: {
        // 현재 요청의 쿠키를 반환한다.
        getAll() {
          return request.cookies.getAll();
        },
        // 갱신된 쿠키를 반영한다.
        setAll(cookiesToSet) {
          cookiesToSet.forEach(({ name, value }) =>
            request.cookies.set(name, value),
          );
          supabaseResponse = NextResponse.next({
            request,
          });
          cookiesToSet.forEach(({ name, value, options }) =>
            supabaseResponse.cookies.set(name, value, options),
          );
        },
      },
    },
  );

  // 클라이언트 생성 직후 getClaims()를 호출해야 세션이 유지된다.
  // 3. 인증 정보 갱신
  await supabase.auth.getClaims();

  // 갱신된 쿠키를 유지하려면 같은 응답 객체를 반환해야 한다.

  return supabaseResponse;
}
