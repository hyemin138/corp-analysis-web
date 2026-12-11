/* 로그인 및 로그아웃 서버 액션
 * 입력: 로그인 폼, Supabase 또는 데모 인증
 * 출력: 세션 쿠키 및 화면 이동
 * 주의: 서버에서 계정 유형과 실제 권한을 비교한다.
 */
"use server";

import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { authMode, DEMO_COOKIE } from "./session";
import { demoLogin, issueDemoToken } from "./demo-token";
import { safeReturnPath } from './return-path';

// 입력값과 계정 권한을 확인한 뒤 로그인한다.
export async function login(_previous: string | null, form: FormData): Promise<string | null> {
  // 1. 로그인 입력값과 계정 유형 확인
  const email = String(form.get("email") ?? "").trim();
  const password = String(form.get("password") ?? "");
  const role = form.get("role");
  if ((role !== "user" && role !== "admin") || !email || !password) return "이메일과 비밀번호를 확인해 주세요.";
  // 2. 인증 모드에 따라 로그인 및 권한 확인
  const mode = authMode();
  if (mode === "demo") {
    const session = demoLogin(email, password, role);
    if (!session) return "선택한 유형에 맞는 계정 정보를 확인해 주세요.";
    (await cookies()).set(DEMO_COOKIE, issueDemoToken(session, process.env.TW_DEMO_SECRET!), {
      httpOnly: true, sameSite: "lax", path: "/", maxAge: 8 * 60 * 60,
    });
  } else if (mode === "supabase") {
    const supabase = await createClient();
    const { data, error } = await supabase.auth.signInWithPassword({ email, password });
    if (error || !data.user) return "로그인에 실패했습니다. 계정 정보를 확인해 주세요.";
    const actual = data.user.app_metadata?.role === "admin" ? "admin" : "user";
    if (actual !== role) {
      await supabase.auth.signOut({ scope: "local" });
      return "계정 권한과 로그인 유형이 일치하지 않습니다.";
    }
  } else return "인증 설정이 필요합니다. README를 확인해 주세요.";
  // 3. 인증 성공 후 경영진 화면 이동
  redirect(safeReturnPath(form.get('next')));
}
// 로그인 세션을 종료하고 로그인 화면으로 이동한다.
export async function logout() {
  if (authMode() === "supabase") {
    const supabase = await createClient();
    await supabase.auth.signOut({ scope: "local" });
  }
  (await cookies()).delete(DEMO_COOKIE);
  redirect("/auth/login");
}
