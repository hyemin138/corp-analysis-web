/* 로그인 계정 정보 화면
 * 입력: 현재 로그인 세션
 * 출력: 계정 설정 화면
 * 주의: 세션을 먼저 확인한다.
 */
import { requireSession } from "@/lib/auth/session";
import { ThemeSwitcher } from "@/components/theme-switcher";
import { logout } from "@/lib/auth/actions";
// 로그인 계정 정보 화면를 표시한다.
export default async function Page() {
  const session = await requireSession();
  return <div className="space-y-6"><header><h1 className="text-3xl font-bold">마이페이지 · 설정</h1><p className="mt-2 text-sm text-muted-foreground">계정 정보 및 화면 설정</p></header><section className="max-w-2xl space-y-5 rounded-2xl border bg-card p-6 shadow-sm"><div><p className="text-sm text-muted-foreground">이메일</p><p className="mt-1 font-medium break-all">{session.email}</p></div><div><p className="text-sm text-muted-foreground">계정 유형</p><p className="mt-1 font-medium">{session.role === "admin" ? "관리자" : "사용자"}</p></div><div className="flex items-center justify-between border-t pt-4"><span className="text-sm">화면 테마</span><ThemeSwitcher /></div><form action={logout}><button className="rounded-lg border px-4 py-2 text-sm hover:bg-accent">로그아웃</button></form></section></div>;
}
