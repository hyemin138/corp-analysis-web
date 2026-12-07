import { Suspense } from "react";
import { EmbeddedReport } from "@/features/dashboard/embedded-report";

// A·B·C·D 이동에서만 유지하며 다른 화면 또는 로그아웃 시 해제한다.
export default function AnalysisLayout({ children }: { children: React.ReactNode }) {
  return <><Suspense fallback={null}><EmbeddedReport /></Suspense>{children}</>;
}
