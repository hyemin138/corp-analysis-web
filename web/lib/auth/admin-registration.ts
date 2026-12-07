/* 관리자 가입 입력값과 비밀 코드 검증
 * 입력: 가입 FormData, 서버 가입 코드
 * 출력: 정규화된 가입 정보 또는 오류
 * 주의: 최소 32자 코드 및 상수 시간 비교를 유지한다.
 */
import { createHash, timingSafeEqual } from "node:crypto";

// 가입 코드 길이와 해시를 상수 시간 비교로 검증한다.
export function validRegistrationCode(provided: string, expected: string | undefined): boolean {
  if (!expected || expected.length < 32 || !provided || provided.length > 512) return false;
  // 코드 문자열을 SHA-256 해시로 변환한다.
  const digest = (value: string) => createHash("sha256").update(value).digest();
  return timingSafeEqual(digest(provided), digest(expected));
}

// 가입 코드와 이메일 및 비밀번호를 검증한다.
export function validateAdminRegistration(form: FormData, code: string | undefined) {
  const email = String(form.get("email") ?? "").trim().toLowerCase();
  const password = String(form.get("password") ?? "");
  const repeat = String(form.get("repeat-password") ?? "");
  if (!validRegistrationCode(String(form.get("registration-code") ?? ""), code)) return { error: "관리자 가입 코드를 확인해 주세요." } as const;
  if (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return { error: "올바른 이메일 주소를 입력해 주세요." } as const;
  if (password.length < 8 || password.length > 72) return { error: "비밀번호는 8~72자로 입력해 주세요." } as const;
  if (password !== repeat) return { error: "비밀번호가 일치하지 않습니다." } as const;
  return { email, password } as const;
}
