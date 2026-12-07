/* Next.js 요청의 세션 갱신 연결
 * 입력: NextRequest, lib/supabase/proxy.ts
 * 출력: 세션 갱신 응답
 * 주의: 정적 파일과 이미지는 매칭에서 제외한다.
 */
import { updateSession } from "@/lib/supabase/proxy";
import { type NextRequest } from "next/server";

// 요청을 Supabase 세션 갱신 함수로 전달한다.
export async function proxy(request: NextRequest) {
  return await updateSession(request);
}

export const config = {
  matcher: [
    /* 정적 파일, 이미지 최적화 경로 및 이미지 확장자는 제외한다. */
    "/((?!_next/static|_next/image|favicon.ico|.*\\.(?:svg|png|jpg|jpeg|gif|webp)$).*)",
  ],
};
