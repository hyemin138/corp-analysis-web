/* 관리자 계정 생성 서버 액션
 * 입력: 가입 폼, 서비스 롤 키, 관리자 가입 코드
 * 출력: Supabase 관리자 계정
 * 주의: 관리자 키와 가입 코드는 서버에서만 사용한다.
 */
"use server";

import { createClient } from "@supabase/supabase-js";
import { redirect } from "next/navigation";
import { authMode } from "./session";
import { validateAdminRegistration } from "./admin-registration";

// 서버의 가입 코드 검증 후 관리자 계정을 생성한다.
export async function registerAdmin(_previous: string | null, form: FormData): Promise<string | null> {
  // 1. 서버 가입 설정 확인
  const serviceKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
  const code = process.env.TW_ADMIN_REGISTRATION_CODE;
  if (authMode() !== "supabase" || !serviceKey || !code || code.length < 32) {
    return "관리자 회원가입 설정이 필요합니다. 운영자에게 문의해 주세요.";
  }
  // 2. 가입 입력값 검증
  const result = validateAdminRegistration(form, code);
  if ("error" in result) return result.error ?? "가입 정보를 확인해 주세요.";
  // 3. 관리자 계정 생성 요청
  try {
    // 가입 코드 검증 후에만 서버 관리자 클라이언트를 생성한다.
    const supabase = createClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, serviceKey, {
      auth: { autoRefreshToken: false, persistSession: false, detectSessionInUrl: false },
    });
    // 관리자 권한은 서버의 app_metadata에서만 부여한다.
    const { error } = await supabase.auth.admin.createUser({
      email: result.email,
      password: result.password,
      email_confirm: true,
      app_metadata: { role: "admin" },
    });
    if (error) return "관리자 계정을 만들지 못했습니다. 이미 등록된 이메일이거나 가입 설정이 올바르지 않을 수 있습니다.";
  } catch {
    return "관리자 계정 생성 중 오류가 발생했습니다. 운영자에게 문의해 주세요.";
  }
  redirect("/auth/admin/sign-up/success");
}
