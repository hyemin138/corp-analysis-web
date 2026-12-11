import { Suspense } from "react";
import { EmbeddedReport } from "@/features/dashboard/embedded-report";
import { requireSession } from '@/lib/auth/session';
import { createHash } from 'node:crypto';

// A·B·C·D 이동에서만 유지하며 다른 화면 또는 로그아웃 시 해제한다.
export default async function AnalysisLayout({ children }: { children: React.ReactNode }) {
  const session = await requireSession();
  const version = createHash('sha256').update(session.email+'\0'+session.role).digest('hex');
  return <><Suspense fallback={null}><EmbeddedReport initialVersion={version} /></Suspense>{children}</>;
}
