/* 인증 모드 및 세션 권한 검사
 * 입력: 환경변수, 쿠키, Supabase 사용자
 * 출력: 세션 또는 로그인/권한 리디렉션
 * 주의: 이용 정지 계정은 세션을 인정하지 않는다.
 */
import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { createClient } from "@/lib/supabase/server";
import { readDemoToken, type Session } from "./demo-token";
import { cache } from 'react';

export const DEMO_COOKIE = "tw_demo_session";
// 환경변수와 실행 환경으로 인증 모드를 결정한다.
export function authMode() {
  if (process.env.NEXT_PUBLIC_SUPABASE_URL && process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY) return "supabase";
  if (process.env.NODE_ENV === "development" && process.env.TW_DEMO_SECRET && process.env.TW_DEMO_SECRET.length >= 32) return "demo";
  return "unconfigured";
}
// 쿠키 또는 Supabase에서 유효한 로그인 세션을 확인한다.
export const getSession = cache(async function getSession(): Promise<Session | null> {
  // 1. 인증 모드 및 데모 세션 검사
  const mode = authMode();
  if (mode === "demo") {
    const token = (await cookies()).get(DEMO_COOKIE)?.value;
    return token ? readDemoToken(token, process.env.TW_DEMO_SECRET!) : null;
  }
  // 2. Supabase 사용자와 이용 정지 여부 확인
  if (mode !== "supabase") return null;
  const supabase = await createClient();
  const { data, error } = await supabase.auth.getUser();
  if (error || !data.user) return null;

  if (
    data.user.banned_until &&
    new Date(data.user.banned_until).getTime() > Date.now()
  ) {
    return null;
  }
  return { email: data.user.email ?? "", role: data.user.app_metadata?.role === "admin" ? "admin" : "user", demo: false };
});
// 세션이 없으면 로그인 페이지로 이동한다.
export async function requireSession() {
  const session = await getSession();
  if (!session) redirect("/auth/login");
  return session;
}
// 관리자가 아니면 경영진 페이지로 이동한다.
export async function requireAdmin() {
  const session = await requireSession();
  if (session.role !== "admin") redirect("/protected/executive");
  return session;
}
