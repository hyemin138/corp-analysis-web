/* 데모 로그인 및 관리자 가입 검증 테스트
 * 입력: lib/auth/demo-token.ts, lib/auth/admin-registration.ts
 * 출력: Node 테스트 결과
 * 주의: 테스트 전용 계정과 비밀값을 사용한다.
 */
import test from "node:test";
import assert from "node:assert/strict";
import { demoLogin, issueDemoToken, readDemoToken } from "../lib/auth/demo-token.ts";
const secret = "test-only-secret-that-is-at-least-32-characters";
// 사용자와 관리자 계정 유형을 구분한다.
test("separate user and admin credentials", () => {
  assert.equal(demoLogin("user@tw.local", "User1234!", "user").role, "user");
  assert.equal(demoLogin("admin@tw.local", "Admin1234!", "admin").role, "admin");
  assert.equal(demoLogin("user@tw.local", "User1234!", "admin"), null);
  assert.equal(demoLogin("admin@tw.local", "wrong", "admin"), null);
});
// 서명 변조와 토큰 만료를 검증한다.
test("signed role, invalid signature and expiry", () => {
  const user = demoLogin("user@tw.local", "User1234!", "user");
  const token = issueDemoToken(user, secret, 1000);
  assert.deepEqual(readDemoToken(token, secret, 1001), user);
  const [payload, signature] = token.split(".");
  const changed = JSON.parse(Buffer.from(payload, "base64url").toString());
  changed.role = "admin"; changed.email = "admin@tw.local";
  assert.equal(readDemoToken(`${Buffer.from(JSON.stringify(changed)).toString("base64url")}.${signature}`, secret, 1001), null);
  assert.equal(readDemoToken(token, "wrong-secret", 1001), null);
  assert.equal(readDemoToken(token, secret, 1000 + 8 * 60 * 60 * 1000), null);
});

// 클라이언트가 전달한 역할로 관리자 권한을 부여하지 않는다.
import { validRegistrationCode, validateAdminRegistration } from "../lib/auth/admin-registration.ts";
const registrationCode = "a-real-deployment-must-generate-a-random-code";
// 안전한 가입 코드 설정 조건을 검증한다.
test("admin registration fails closed without a strong configured code", () => {
  assert.equal(validRegistrationCode(registrationCode, undefined), false);
  assert.equal(validRegistrationCode("short", "short"), false);
  assert.equal(validRegistrationCode("wrong", registrationCode), false);
  assert.equal(validRegistrationCode(registrationCode, registrationCode), true);
});
// 관리자 가입 입력과 클라이언트 역할 무시를 검증한다.
test("admin registration validates input and ignores client-supplied role", () => {
  const form = new FormData();
  form.set("email", " Admin@Example.com ");
  form.set("password", "Password123!");
  form.set("repeat-password", "Password123!");
  form.set("registration-code", registrationCode);
  form.set("role", "user");
  assert.deepEqual(validateAdminRegistration(form, registrationCode), { email: "admin@example.com", password: "Password123!" });
  form.set("repeat-password", "different");
  assert.ok("error" in validateAdminRegistration(form, registrationCode));
  form.set("repeat-password", "Password123!");
  form.set("email", "invalid");
  assert.ok("error" in validateAdminRegistration(form, registrationCode));
  form.set("email", "admin@example.com");
  form.set("registration-code", "wrong");
  assert.ok("error" in validateAdminRegistration(form, registrationCode));
});
