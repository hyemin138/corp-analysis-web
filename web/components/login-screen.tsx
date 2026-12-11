/* BOOST 인증 화면 공통 레이아웃
 * 입력: public/login 이미지, 계정 유형, 폼
 * 출력: 사용자 또는 관리자 인증 화면
 * 주의: 계정 유형별 색상과 이미지를 구분한다.
 */
import { LoginForm } from "@/components/login-form";
import type { Role } from "@/lib/auth/demo-token";
import Image from "next/image";
import styles from "./login-screen.module.css";

// 계정 유형별 인증 화면 레이아웃을 렌더링한다.
export function AuthScreen({ role, children }: {
  role: Role;
  children: React.ReactNode;
}) {
  const admin = role === "admin";

  return (
    <main className={`${styles.screen} ${admin ? styles.admin : styles.user}`} lang="ko">
      <div className={styles.layout}>
        <section className={styles.visual} aria-label="BOOST 소개">
          <div className={styles.intro}>
            <div className={styles.brand}>
              <span className={styles.mark} aria-hidden="true" />
              <div>
                <strong>BOOST</strong>
                <small>태웅로직스 경영 브리핑</small>
              </div>
            </div>
            <p className={styles.tagline}>
              {admin ? "관리자 콘솔 · 가입 및 데이터 관리" : "태웅로직스 경영 브리핑, 숫자로 가볍게"}
            </p>
          </div>
          <Image
            className={styles.art}
            src={admin ? "/login/admin.webp" : "/login/user.webp"}
            width={1200}
            height={1200}
            sizes="(max-width: 800px) 250px, (max-width: 1200px) 45vw, 640px"
            alt=""
            priority
          />
        </section>
        <div className={styles.formArea}>
          {children}
        </div>
      </div>
    </main>
  );
}

// 공통 레이아웃에 로그인 폼을 연결한다.
export function LoginScreen({ role, mode, returnTo }: { role: Role; mode: "demo" | "supabase" | "unconfigured"; returnTo?: string }) {
  return <AuthScreen role={role}><LoginForm role={role} mode={mode} returnTo={returnTo} /></AuthScreen>;
}
