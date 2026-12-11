/* Next.js 빌드와 보고서 파일 포함 설정
 * 입력: features/dashboard/report/report.html
 * 출력: 빌드 설정
 * 주의: 배포 시 HTML 파일 추적 설정을 유지한다.
 */
import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  cacheComponents: false,
  outputFileTracingIncludes: {
    "/api/dashboard-report": ["./features/dashboard/report/report.html"],
    "/api/dashboard-report/pdf": ["./features/dashboard/report/report.html"],
  },
};

export default nextConfig;
