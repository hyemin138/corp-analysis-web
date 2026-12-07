/* 보호 경로의 기본 진입점
 * 입력: 로그인 세션
 * 출력: 경영진 페이지 리디렉션
 * 주의: 로그인을 먼저 검사한다.
 */
import { redirect } from "next/navigation";
import { requireSession } from "@/lib/auth/session";
// 보호 경로의 기본 진입점를 표시한다.
export default async function Page() { await requireSession(); redirect("/protected/executive"); }
