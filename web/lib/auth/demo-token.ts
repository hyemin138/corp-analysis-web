/* 로컬 데모 인증 및 서명 토큰 관리
 * 입력: 데모 계정 정보, 서명 비밀값
 * 출력: 세션 또는 서명 토큰
 * 주의: 실제 배포 인증으로 사용하지 않는다.
 */
import { createHmac, timingSafeEqual } from "node:crypto";

export type Role = "user" | "admin";
export type Session = { email: string; role: Role; demo: boolean };
const accounts = {
  user: { email: "user@tw.local", password: "User1234!" },
  admin: { email: "admin@tw.local", password: "Admin1234!" },
};
// 데모 계정의 이메일, 비밀번호, 역할을 검사한다.
export function demoLogin(email: string, password: string, role: Role): Session | null {
  const account = accounts[role];
  return email.toLowerCase() === account.email && password === account.password
    ? { email: account.email, role, demo: true } : null;
}
// 토큰 본문의 HMAC 서명을 계산한다.
function sign(payload: string, secret: string) {
  return createHmac("sha256", secret).update(payload).digest("base64url");
}
// 세션과 만료 시각을 포함한 서명 토큰을 발급한다.
export function issueDemoToken(session: Session, secret: string, now = Date.now()) {
  const payload = Buffer.from(JSON.stringify({ ...session, exp: now + 8 * 60 * 60 * 1000 })).toString("base64url");
  return `${payload}.${sign(payload, secret)}`;
}
// 서명과 유효 기간을 검증하여 데모 세션을 반환한다.
export function readDemoToken(token: string, secret: string, now = Date.now()): Session | null {
  try {
    const [payload, signature, extra] = token.split(".");
    if (!payload || !signature || extra !== undefined) return null;
    const actual = Buffer.from(signature);
    const expected = Buffer.from(sign(payload, secret));
    if (actual.length !== expected.length || !timingSafeEqual(actual, expected)) return null;
    const value = JSON.parse(Buffer.from(payload, "base64url").toString());
    if ((value.role !== "user" && value.role !== "admin") || value.demo !== true ||
        value.email !== accounts[value.role as Role].email || typeof value.exp !== "number" || value.exp <= now) return null;
    return { email: value.email, role: value.role, demo: true };
  } catch { return null; }
}
