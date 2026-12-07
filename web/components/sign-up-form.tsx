/* 일반 사용자 회원가입 폼
 * 입력: 이메일, 비밀번호, 비밀번호 확인
 * 출력: Supabase 가입 요청
 * 주의: 비밀번호 일치 여부를 먼저 확인한다.
 */
"use client";

import { cn } from "@/lib/utils";
import { createClient } from "@/lib/supabase/client";
import styles from "./login-screen.module.css";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";

// 사용자 회원가입 입력 폼을 표시한다.
export function SignUpForm({
  className,
  ...props
}: React.ComponentPropsWithoutRef<"div">) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [repeatPassword, setRepeatPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const router = useRouter();

  // 비밀번호 확인 후 Supabase 회원가입을 요청한다.
  const handleSignUp = async (e: React.SubmitEvent<HTMLFormElement>) => {
    // 1. 제출 기본 동작 중지 및 요청 상태 설정
    e.preventDefault();
    const supabase = createClient();
    setIsLoading(true);
    setError(null);

    // 2. 비밀번호 일치 여부 검사
    if (password !== repeatPassword) {
      setError("Passwords do not match");
      setIsLoading(false);
      return;
    }

    // 3. Supabase 가입 요청 및 결과 처리
    try {
      const { error } = await supabase.auth.signUp({
        email,
        password,
        options: {
          emailRedirectTo: `${window.location.origin}/protected`,
        },
      });
      if (error) throw error;
      router.push("/auth/sign-up-success");
    } catch (error: unknown) {
      setError(error instanceof Error ? error.message : "An error occurred");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className={cn(styles.card, styles.registerCard, className)} {...props}>
      <h1>사용자 회원가입</h1>
      <p className={styles.description}>회사 이메일로 비즈니스 계정을 생성하세요.</p>
      <nav aria-label="회원가입 유형" className={styles.tabs}>
        <Link href="/auth/sign-up" aria-current="page" className={styles.active}>비즈니스 사용자</Link>
        <Link href="/auth/admin/sign-up">관리자</Link>
      </nav>
      <form onSubmit={handleSignUp} className={styles.form}>
        <div className={styles.field}>
          <label htmlFor="email">회사 이메일 <span>*</span></label>
          <input id="email" type="email" placeholder="name@e-tgl.com" autoComplete="email" required value={email} onChange={(e) => setEmail(e.target.value)} />
        </div>
        <div className={styles.field}>
          <label htmlFor="password">비밀번호 <span>*</span></label>
          <input id="password" type="password" autoComplete="new-password" placeholder="비밀번호를 입력하세요" required value={password} onChange={(e) => setPassword(e.target.value)} />
        </div>
        <div className={styles.field}>
          <label htmlFor="repeat-password">비밀번호 확인 <span>*</span></label>
          <input id="repeat-password" type="password" autoComplete="new-password" placeholder="비밀번호를 다시 입력하세요" required value={repeatPassword} onChange={(e) => setRepeatPassword(e.target.value)} />
        </div>
        {error && <p role="alert" className={styles.error}>{error}</p>}
        <button type="submit" className={styles.submit} disabled={isLoading}>{isLoading ? "가입 중..." : "회원가입"}</button>
        <p className={styles.signup}>이미 계정이 있으신가요? <Link href="/auth/login">로그인</Link></p>
      </form>
    </div>
  );
}
