/* 보호 페이지 공통 BOOST 레이아웃
 * 입력: 로그인 세션, 하위 페이지, boost-dashboard.css
 * 출력: 상단 메뉴와 본문 및 하단 영역
 * 주의: 관리자 메뉴는 관리자에게만 표시한다.
 */
export const dynamic = "force-dynamic";

import { DeployButton } from "@/components/deploy-button";
import { ThemeSwitcher } from "@/components/theme-switcher";
import { Button } from "@/components/ui/button";
import { Sidebar } from "@/components/dashboard/sidebar";
import { requireSession } from "@/lib/auth/session";
import { logout } from "@/lib/auth/actions";
import Link from "next/link";
import "./boost-dashboard.css";

// 인증 후 공통 메뉴와 하위 페이지를 표시한다.
export default async function ProtectedLayout({ children }: { children: React.ReactNode }) {
  const session = await requireSession();
  return (
    <div className="boost-shell">
      <header className="boost-header">
        <div className="boost-header-inner">
          <Link href="/protected/executive" className="boost-brand"><span className="boost-mark" aria-hidden="true"/><span><strong>BOOST</strong><small>태웅로직스 경영 브리핑</small></span></Link>
          <Sidebar role={session.role} showAdminMenu={false} />
          <div className="boost-account">
            <span className="boost-account-id">{session.role === "admin" ? "관리자" : "사용자"} · {session.email}</span>
            <Button asChild size="sm" variant="outline"><Link href="/protected/account">설정</Link></Button>
            {session.role === "admin" && <Button asChild size="sm" variant="outline"><Link href="/protected/admin">관리자</Link></Button>}
            <form action={logout} data-auth-action="logout"><Button size="sm" type="submit">Logout</Button></form>
          </div>
        </div>
      </header>
      <main className="boost-content">{children}</main>
      <footer className="boost-footer">
        <div className="boost-footer-inner">
          <Link href="/protected/executive" className="boost-brand"><span className="boost-mark" aria-hidden="true"/><span><strong>BOOST</strong><small>태웅로직스 경영 브리핑</small></span></Link>
          <div className="boost-footer-tools"><p>Powered by <a href="https://supabase.com/?utm_source=create-next-app&utm_medium=template&utm_term=nextjs" target="_blank" className="font-bold hover:underline" rel="noreferrer">Supabase</a></p><DeployButton/><ThemeSwitcher/></div>
        </div>
      </footer>
    </div>
  );
}
