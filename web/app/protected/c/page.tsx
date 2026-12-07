/* C 외부시장 분석 페이지
 * 입력: 세션, 앵커, features/dashboard/embedded-report.tsx
 * 출력: 해당 영역 보고서 iframe
 * 주의: 로그인을 확인하고 기존 분석 보고서를 표시한다.
 */
import { requireSession } from "@/lib/auth/session";
import { EmbeddedReport } from "@/features/dashboard/embedded-report";

// C 외부시장 분석 페이지를 표시한다.
export default async function Page({
  searchParams,
}: {
  searchParams: Promise<{ reportHash?: string | string[] }>;
}) {
  await requireSession();
  const { reportHash } = await searchParams;
  return <EmbeddedReport part="C" anchor={reportHash} />;
}
