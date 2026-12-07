/* 웹 전체의 루트 레이아웃
 * 입력: app/globals.css, 하위 페이지
 * 출력: 공통 HTML 및 테마
 * 주의: 전역 스타일과 테마 제공자를 유지한다.
 */
import type { Metadata } from "next";
import { Geist } from "next/font/google";
import { ThemeProvider } from "next-themes";
import "./globals.css";

const defaultUrl = process.env.VERCEL_URL
  ? `https://${process.env.VERCEL_URL}`
  : "http://localhost:3000";

export const metadata: Metadata = {
  metadataBase: new URL(defaultUrl),
  title: "BOOST | 태웅로직스 경영 브리핑",
  description: "태웅로직스 재무진단, 고객산업, 외부시장 및 경영전략 대시보드",
};

const geistSans = Geist({
  variable: "--font-geist-sans",
  display: "swap",
  subsets: ["latin"],
});

// 공통 HTML 구조와 테마를 렌더링한다.
export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ko" suppressHydrationWarning>
      <body className={`${geistSans.className} antialiased`}>
        <ThemeProvider
          attribute="class"
          defaultTheme="system"
          enableSystem
          disableTransitionOnChange
        >
          {children}
        </ThemeProvider>
      </body>
    </html>
  );
}
