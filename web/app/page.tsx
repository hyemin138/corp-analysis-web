/* 첫 접속 시 로그인 폼 또는 인증된 메인 제공
 * 입력: lib/auth/session.ts
 * 출력: 로그인 폼 또는 경영진 페이지 리디렉션
 * 주의: 로그인 여부에 따라 분기한다.
 */
export const dynamic = "force-dynamic";

import { redirect } from "next/navigation";
import { authMode, getSession } from "@/lib/auth/session";
import { LoginScreen } from "@/components/login-screen";
// 비인증 첫 접속의 불필요한 로그인 경로 왕복을 줄인다.
export default async function Home() {
  if (await getSession()) redirect("/protected/executive");
  return <LoginScreen role="user" mode={authMode()} />;
}
