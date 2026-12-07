/* 이메일 인증 토큰 처리
 * 입력: 요청 URL의 token_hash, type, next
 * 출력: 인증 후 리디렉션
 * 주의: 외부 URL로 이동하지 않도록 경로를 검사한다.
 */
import { authMode } from "@/lib/auth/session";
import { createClient } from "@/lib/supabase/server";
import { type EmailOtpType } from "@supabase/supabase-js";
import { redirect } from "next/navigation";
import { type NextRequest } from "next/server";

// 이메일 인증 토큰 처리 요청을 처리한다.
export async function GET(request: NextRequest) {
  if (authMode() !== "supabase") redirect("/auth/login");
  // 1. 인증 토큰과 이동 경로 확인
  const { searchParams } = new URL(request.url);
  const token_hash = searchParams.get("token_hash");
  const type = searchParams.get("type") as EmailOtpType | null;
  const target = searchParams.get("next") ?? "/";
  const next = target.startsWith("/") && !target.startsWith("//") && !target.includes("\\") ? target : "/protected/executive";

  // 2. 인증 토큰 검증
  if (token_hash && type) {
    const supabase = await createClient();

    const { error } = await supabase.auth.verifyOtp({
      type,
      token_hash,
    });
    if (!error) {
      // 인증 성공 시 허용된 내부 경로로 이동
      redirect(next);
    } else {
      // 인증 실패 시 오류 안내 페이지로 이동
      redirect(`/auth/error?error=${error?.message}`);
    }
  }

  // 인증 실패 시 오류 안내 페이지로 이동
  redirect(`/auth/error?error=No token hash or type`);
}
