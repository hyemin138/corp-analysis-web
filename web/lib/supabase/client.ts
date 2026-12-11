/* 브라우저 Supabase 클라이언트 생성
 * 입력: 공개 Supabase URL 및 키
 * 출력: 브라우저 클라이언트
 * 주의: 서비스 롤 키를 사용하지 않는다.
 */
import { createBrowserClient } from "@supabase/ssr";
const observed = new WeakSet<object>();

// 현재 실행 환경에 맞는 Supabase 클라이언트를 생성한다.
export function createClient() {
  const client = createBrowserClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
  );
  if (!observed.has(client)) {
    observed.add(client);
    let token: string | undefined;
    client.auth.onAuthStateChange((event, session) => {
      if (event === 'INITIAL_SESSION') { token = session?.access_token; return; }
      if (event === 'SIGNED_IN' && token === session?.access_token) return;
      token = session?.access_token;
      window.dispatchEvent(new Event('tw:supabase-auth'));
    });
  }
  return client;
}
