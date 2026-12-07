/* 경영진 대시보드 페이지
 * 입력: features/dashboard/market-dashboard.tsx, 세션
 * 출력: 시장 대시보드
 * 주의: 로그인 사용자만 접근한다.
 */
import { requireSession } from "@/lib/auth/session";
import { MarketDashboard } from "@/features/dashboard/market-dashboard";
// 경영진 대시보드 페이지를 표시한다.
export default async function Page() { await requireSession(); return <MarketDashboard />; }
