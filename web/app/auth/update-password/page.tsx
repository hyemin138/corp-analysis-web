/* 새 비밀번호 설정 페이지
 * 입력: components/update-password-form.tsx
 * 출력: 비밀번호 변경 화면
 * 주의: 재설정 세션이 필요하다.
 */
import { redirect } from "next/navigation";
import { authMode } from "@/lib/auth/session";
import { UpdatePasswordForm } from "@/components/update-password-form";

// 새 비밀번호 설정 페이지를 표시한다.
export default function Page() {
  if (authMode() !== "supabase") redirect("/auth/login");
  return (
    <div className="flex min-h-svh w-full items-center justify-center p-6 md:p-10">
      <div className="w-full max-w-sm">
        <UpdatePasswordForm />
      </div>
    </div>
  );
}
