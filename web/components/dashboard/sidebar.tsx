/* 대시보드 메뉴와 활성 경로 표시
 * 입력: 현재 경로, 사용자 권한
 * 출력: 메뉴 링크
 * 주의: 관리자 메뉴 노출은 권한에 따라 결정한다.
 */
"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

const dashboards = [
  {
    href: "/protected/executive",
    title: "경영진 대시보드",
  },
  {
    href: "/protected/a",
    title: "A 재무진단",
  },
  {
    href: "/protected/b",
    title: "B 고객산업",
  },
  {
    href: "/protected/c",
    title: "C 외부시장",
  },
  {
    href: "/protected/d",
    title: "D 경영전략",
  },
];

// 현재 경로에 맞는 메뉴와 권한별 링크를 표시한다.
export function Sidebar({
  role,
  showAdminMenu = true,
}: {
  role: "user" | "admin";
  showAdminMenu?: boolean;
}) {
  const pathname = usePathname();

  return (
    <div className="boost-nav-wrap">

      <nav className="boost-nav" aria-label="대시보드">

        <div className="boost-nav-group">

          <p className="boost-nav-label">
            DASHBOARD
          </p>

          {dashboards.map(({ href, title }) => {

            const active =
              pathname === href ||
              pathname.startsWith(href + "/");

            return (
              <Link
                key={href}
                href={href}
                aria-current={active ? "page" : undefined}
                className={`boost-nav-link ${
                  active ? "is-active" : ""
                }`}
              >
                <span
                  className="boost-nav-dot"
                  aria-hidden="true"
                />
                {title}
              </Link>
            );
          })}

        </div>

        {showAdminMenu && role === "admin" && (
          <div className="boost-nav-group">

            <p className="boost-nav-label">
              ADMIN
            </p>

            <Link
              href="/protected/admin"
              aria-current={
                pathname === "/protected/admin"
                  ? "page"
                  : undefined
              }
              className={`boost-nav-link ${
                pathname === "/protected/admin"
                  ? "is-active"
                  : ""
              }`}
            >
              <span
                className="boost-nav-dot"
                aria-hidden="true"
              />
              회원 관리
            </Link>

          </div>
        )}

      </nav>

    </div>
  );
}