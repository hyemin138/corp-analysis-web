/* 사용자 회원가입 페이지
 * 입력: components/sign-up-form.tsx
 * 출력: 사용자 가입 화면
 * 주의: Supabase 가입 기능을 사용한다.
 */
import { redirect } from "next/navigation";
import { authMode } from "@/lib/auth/session";
import { AuthScreen } from "@/components/login-screen";
import { SignUpForm } from "@/components/sign-up-form";

// 사용자 회원가입 페이지를 표시한다.
export default function Page() {
  if (authMode() !== "supabase") redirect("/auth/login");
  return <AuthScreen role="user"><SignUpForm /></AuthScreen>;
}
