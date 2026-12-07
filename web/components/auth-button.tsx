/* Supabase 인증 상태 표시
 * 입력: Supabase 세션 정보
 * 출력: 로그인 또는 로그아웃 UI
 * 주의: 현재 인증 상태를 기준으로 표시한다.
 */
import Link from "next/link";
import { Button } from "./ui/button";
import { createClient } from "@/lib/supabase/server";
import { LogoutButton } from "./logout-button";

// 인증 상태에 맞는 버튼을 표시한다.
export async function AuthButton() {
  const supabase = await createClient();

  // getUser()를 통한 사용자 조회도 가능하다.
  const { data } = await supabase.auth.getClaims();

  const user = data?.claims;

  return user ? (
    <div className="flex items-center gap-4">
      Hey, {user.email}!
      <LogoutButton />
    </div>
  ) : (
    <div className="flex gap-2">
      <Button asChild size="sm" variant={"outline"}>
        <Link href="/auth/login">Sign in</Link>
      </Button>
      <Button asChild size="sm" variant={"default"}>
        <Link href="/auth/sign-up">Sign up</Link>
      </Button>
    </div>
  );
}
