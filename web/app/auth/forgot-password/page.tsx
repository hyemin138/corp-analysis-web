/* 비밀번호 재설정 요청 페이지
 * 입력: components/forgot-password-form.tsx
 * 출력: 재설정 요청 화면
 * 주의: 실제 메일 전송은 폼에서 처리한다.
 */
import { redirect } from "next/navigation";
import { authMode } from "@/lib/auth/session";
import { ForgotPasswordForm } from "@/components/forgot-password-form";

// 비밀번호 재설정 요청 페이지를 표시한다.
export default function Page() {
  if (authMode() !== "supabase") redirect("/auth/login");
  return (
    <div className="flex min-h-svh w-full items-center justify-center p-6 md:p-10">
      <div className="w-full max-w-sm">
        <ForgotPasswordForm />
      </div>
    </div>
  );
}
