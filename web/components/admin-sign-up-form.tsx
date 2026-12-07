/* 관리자 회원가입 입력 폼
 * 입력: 이메일, 비밀번호, 가입 코드
 * 출력: 관리자 가입 서버 액션 요청
 * 주의: 가입 코드와 관리자 키는 서버에서 검증한다.
 */
"use client";

import { useActionState } from "react";
import Link from "next/link";
import { registerAdmin } from "@/lib/auth/admin-registration-actions";
import styles from "./login-screen.module.css";

// 관리자 가입 입력값과 서버 처리 상태를 표시한다.
export function AdminSignUpForm({ enabled }: { enabled: boolean }) {
  const [error, action, pending] = useActionState(registerAdmin, null);
  return (
    <section className={`${styles.card} ${styles.registerCard}`}>
      <span className={styles.adminBadge}>ADMIN ONLY</span>
      <h1>관리자 회원가입</h1>
      <p className={styles.description}>운영자에게 발급받은 관리자 가입 코드가 필요합니다.</p>
      <nav aria-label="회원가입 유형" className={styles.tabs}>
        <Link href="/auth/sign-up">비즈니스 사용자</Link>
        <Link href="/auth/admin/sign-up" aria-current="page" className={styles.active}>관리자</Link>
      </nav>
      <form action={action} className={styles.form}>
        <div className={styles.field}><label htmlFor="email">관리자 이메일 <span>*</span></label><input id="email" name="email" type="email" placeholder="admin@boost-team.kr" autoComplete="email" required maxLength={254} /></div>
        <div className={styles.field}><label htmlFor="password">비밀번호 <span>*</span></label><input id="password" name="password" type="password" autoComplete="new-password" placeholder="8자 이상 입력하세요" required minLength={8} maxLength={72} /></div>
        <div className={styles.field}><label htmlFor="repeat-password">비밀번호 확인 <span>*</span></label><input id="repeat-password" name="repeat-password" type="password" autoComplete="new-password" placeholder="비밀번호를 다시 입력하세요" required minLength={8} maxLength={72} /></div>
        <div className={styles.field}><label htmlFor="registration-code">관리자 가입 코드 <span>*</span></label><input id="registration-code" name="registration-code" type="password" autoComplete="off" placeholder="발급받은 가입 코드" required maxLength={512} /></div>
        {!enabled && <p className={styles.notice}>실제 Supabase와 관리자 가입 설정이 필요합니다. README를 확인해 주세요.</p>}
        {error && <p role="alert" className={styles.error}>{error}</p>}
        <button type="submit" className={styles.submit} disabled={pending || !enabled}>{pending ? "가입 중..." : "관리자 회원가입"}</button>
        <p className={styles.signup}>이미 계정이 있으신가요? <Link href="/auth/admin">관리자 로그인</Link></p>
      </form>
    </section>
  );
}
