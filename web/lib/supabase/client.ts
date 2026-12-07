/* 브라우저 Supabase 클라이언트 생성
 * 입력: 공개 Supabase URL 및 키
 * 출력: 브라우저 클라이언트
 * 주의: 서비스 롤 키를 사용하지 않는다.
 */
import { createBrowserClient } from "@supabase/ssr";

// 현재 실행 환경에 맞는 Supabase 클라이언트를 생성한다.
export function createClient() {
  return createBrowserClient(
    process.env.NEXT_PUBLIC_SUPABASE_URL!,
    process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY!,
  );
}
