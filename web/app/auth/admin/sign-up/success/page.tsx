/* 관리자 회원가입 완료 페이지
 * 입력: 가입 완료 경로
 * 출력: 가입 완료 안내
 * 주의: 계정 생성은 서버 액션에서 처리한다.
 */
import Link from "next/link";
import { AuthScreen } from "@/components/login-screen";
import styles from "@/components/login-screen.module.css";

// 관리자 회원가입 완료 페이지를 표시한다.
export default function Page() {
  return <AuthScreen role="admin"><section className={styles.card}>
    <span className={styles.adminBadge}>ADMIN ONLY</span>
    <h1>관리자 회원가입 완료</h1>
    <p className={styles.description}>관리자 로그인 페이지에서 로그인해 주세요.</p>
    <Link href="/auth/admin" className={`${styles.submit} ${styles.actionLink}`}>관리자 로그인</Link>
  </section></AuthScreen>;
}
