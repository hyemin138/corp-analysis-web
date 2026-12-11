/* 사용자 및 관리자 로그인 폼
 * 입력: 이메일, 비밀번호, 계정 유형, 인증 모드
 * 출력: 로그인 서버 액션 요청
 * 주의: 실제 권한 검사는 서버에서 수행한다.
 */
"use client";

import { useActionState, useEffect, useState } from "react";
import Link from "next/link";
import { login } from "@/lib/auth/actions";
import type { Role } from "@/lib/auth/demo-token";
import styles from "./login-screen.module.css";
import { notifySessionChange } from '@/lib/auth/session-probe';

// 계정 유형별 로그인 폼과 처리 상태를 표시한다.
export function LoginForm({ role, mode, returnTo }: {
  role: Role;
  mode: "demo" | "supabase" | "unconfigured";
  returnTo?: string;
}) {
  const [error, action, pending] = useActionState(login, null);
  const [visible, setVisible] = useState(false);
  const admin = role === "admin";
  useEffect(() => { notifySessionChange(); }, []);

  return (
    <section className={styles.card}>
      {admin && <span className={styles.adminBadge}>ADMIN ONLY</span>}
      <h1>{admin ? "관리자 로그인" : "다시 오신 걸 환영해요"}</h1>
      <p className={styles.description}>
        {admin ? "관리자 계정으로 로그인하여 계정 및 데이터 관리를 시작하세요."
          : "등록된 계정으로 로그인해 주세요."}
      </p>
      <nav aria-label="로그인 유형" className={styles.tabs}>
        <Link href="/auth/login" aria-current={!admin ? "page" : undefined}
          className={!admin ? styles.active : undefined}>비즈니스 사용자</Link>
        <Link href="/auth/admin" aria-current={admin ? "page" : undefined}
          className={admin ? styles.active : undefined}>관리자</Link>
      </nav>
      {admin && <p className={styles.notice}>관리자 권한이 부여된 계정만 로그인할 수 있습니다.</p>}
      <form action={action} onSubmit={notifySessionChange} className={styles.form}>
        <input type="hidden" name="next" value={returnTo ?? '/protected/executive'} />
        <input type="hidden" name="role" value={role} />
        <div className={styles.field}>
          <label htmlFor="email">{admin ? "관리자 이메일" : "회사 이메일"} <span>*</span></label>
          <input id="email" name="email" type="email" placeholder={admin ? "admin@boost-team.kr" : "name@e-tgl.com"}
            autoComplete="username" required />
        </div>
        <div className={styles.field}>
          <label htmlFor="password">비밀번호 <span>*</span></label>
          <div className={styles.password}>
            <input id="password" name="password" type={visible ? "text" : "password"}
              placeholder="비밀번호를 입력하세요" autoComplete="current-password" required />
            <button type="button" onClick={() => setVisible(v => !v)}
              aria-label={visible ? "비밀번호 숨기기" : "비밀번호 표시"}
              aria-controls="password" aria-pressed={visible}>
              {visible ? "숨기기" : "보기"}
            </button>
          </div>
        </div>
        {mode === "supabase" && (
          <div className={styles.recovery}>
            <Link href="/auth/forgot-password">비밀번호 찾기</Link>
          </div>
        )}
        {error && <p role="alert" className={styles.error}>{error}</p>}
        <button type="submit" className={styles.submit} disabled={pending || mode === "unconfigured"}>
          {pending ? "로그인 중..." : admin ? "관리자 로그인 →" : "로그인"}
        </button>
        {admin ? (
          <p className={styles.signup}>관리자 계정이 없으신가요? <Link href="/auth/admin/sign-up">관리자 회원가입</Link></p>
        ) : mode === "supabase" && (
          <p className={styles.signup}>아직 계정이 없나요? <Link href="/auth/sign-up">비즈니스 계정 가입 신청</Link></p>
        )}
      </form>
      {mode === "demo" && <div className={styles.demo}>
        <p>로컬 시연 전용 계정</p>
        <p>{admin ? "admin@tw.local / Admin1234!" : "user@tw.local / User1234!"}</p>
      </div>}
      {mode === "unconfigured" && <p className={styles.demo}>README의 인증 설정을 완료해 주세요.</p>}
    </section>
  );
}
