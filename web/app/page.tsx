/* 첫 접속 시 세션에 따라 경로 이동
 * 입력: lib/auth/session.ts
 * 출력: 로그인 또는 경영진 페이지 리디렉션
 * 주의: 로그인 여부에 따라 분기한다.
 */
export const dynamic = "force-dynamic";

import { redirect } from "next/navigation";
import { getSession } from "@/lib/auth/session";
// 세션에 따라 첫 화면으로 이동한다.
export default async function Home() {
  redirect((await getSession()) ? "/protected/executive" : "/auth/login");
}
