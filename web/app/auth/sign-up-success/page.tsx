/* 사용자 회원가입 완료 페이지
 * 입력: 가입 완료 경로
 * 출력: 이메일 인증 안내
 * 주의: 가입 완료와 이메일 인증은 별도 단계다.
 */
import { AuthScreen } from "@/components/login-screen";
import styles from "@/components/login-screen.module.css";

// 사용자 회원가입 완료 페이지를 표시한다.
export default function Page() {
  return <AuthScreen role="user"><section className={styles.card}>
    <h1>회원가입이 완료되었습니다</h1>
    <p className={styles.description}>가입하신 이메일로 전송된 인증 메일을 확인해 주세요. 이메일 인증 후 로그인할 수 있습니다.</p>
  </section></AuthScreen>;
}
