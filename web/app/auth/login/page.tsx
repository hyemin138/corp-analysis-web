/* 사용자 로그인 페이지
 * 입력: lib/auth/session.ts, components/login-screen.tsx
 * 출력: 로그인 화면
 * 주의: 인증 모드와 계정 유형을 유지한다.
 */
export const dynamic = "force-dynamic";

import { LoginScreen } from "@/components/login-screen";
import { authMode } from "@/lib/auth/session";
import { safeReturnPath } from '@/lib/auth/return-path';

// 사용자 로그인 페이지를 표시한다.
export default async function Page({ searchParams }: { searchParams: Promise<{ next?: string }> }) {
  return <LoginScreen role="user" mode={authMode()} returnTo={safeReturnPath((await searchParams).next)} />;
}
