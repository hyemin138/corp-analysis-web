/* 관리자 로그인 페이지
 * 입력: lib/auth/session.ts, components/login-screen.tsx
 * 출력: 로그인 화면
 * 주의: 인증 모드와 계정 유형을 유지한다.
 */
export const dynamic = "force-dynamic";

import { LoginScreen } from "@/components/login-screen";
import { authMode } from "@/lib/auth/session";

// 관리자 로그인 페이지를 표시한다.
export default function Page() {
  return <LoginScreen role="admin" mode={authMode()} />;
}
