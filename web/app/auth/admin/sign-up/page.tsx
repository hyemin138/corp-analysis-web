/* 관리자 회원가입 페이지
 * 입력: 관리자 가입 설정, components/admin-sign-up-form.tsx
 * 출력: 관리자 가입 화면
 * 주의: 서버 설정 여부에 따라 가입을 제한한다.
 */
export const dynamic = "force-dynamic";

import { AuthScreen } from "@/components/login-screen";
import { AdminSignUpForm } from "@/components/admin-sign-up-form";
import { authMode } from "@/lib/auth/session";

// 관리자 회원가입 페이지를 표시한다.
export default function Page() {
  const enabled = authMode() === "supabase" && !!process.env.SUPABASE_SERVICE_ROLE_KEY && (process.env.TW_ADMIN_REGISTRATION_CODE?.length ?? 0) >= 32;
  return <AuthScreen role="admin"><AdminSignUpForm enabled={enabled} /></AuthScreen>;
}
