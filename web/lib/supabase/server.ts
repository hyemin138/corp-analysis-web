/* 서버 Supabase 클라이언트 생성
 * 입력: 공개 Supabase 설정, 요청 쿠키
 * 출력: 서버 클라이언트
 * 주의: 요청별로 생성하고 전역 공유하지 않는다.
 */
import { createServerClient } from "@supabase/ssr";
import { cookies } from "next/headers";

// 요청마다 새 클라이언트를 생성한다.
// 현재 실행 환경에 맞는 Supabase 클라이언트를 생성한다.
export async function createClient(transport?: { fetch: typeof fetch; preserveCookies?: () => boolean }) {
  const cookieStore = await cookies();

  return createServerClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
    {
      ...(transport ? { global: { fetch: transport.fetch } } : {}),
      cookies: {
        // 현재 요청의 쿠키를 반환한다.
        getAll() {
          return cookieStore.getAll();
        },
        // 갱신된 쿠키를 반영한다.
        setAll(cookiesToSet) {
          if (transport?.preserveCookies?.()) return;
          try {
            cookiesToSet.forEach(({ name, value, options }) =>
              cookieStore.set(name, value, options),
            );
          } catch {
            // 서버 컴포넌트에서 쿠키를 쓸 수 없는 경우 proxy의 갱신에 맡긴다.
          }
        },
      },
    },
  );
}
