/* 시연용 관리자·사용자 계정 생성
 * 입력: NEXT_PUBLIC_SUPABASE_URL, SUPABASE_SERVICE_ROLE_KEY, DEMO_ADMIN_PASSWORD, DEMO_USER_PASSWORD
 * 출력: Supabase 계정 2개 (이미 있으면 비밀번호와 역할만 맞춤)
 * 주의: 비밀번호는 저장소에 적지 않고 실행할 때 환경변수로만 넘긴다.
 * 실행: node --env-file=.env scripts/seed-demo-accounts.mjs
 */
import { createClient } from "@supabase/supabase-js";

const ACCOUNTS = [
  { email: "demo.admin@example.com", role: "admin", passwordEnv: "DEMO_ADMIN_PASSWORD" },
  { email: "demo.user@example.com", role: "user", passwordEnv: "DEMO_USER_PASSWORD" },
];

// 대소문자·숫자·특수문자를 모두 포함한 12~72자 비밀번호인지 확인한다.
function strongPassword(value) {
  return typeof value === "string" && value.length >= 12 && value.length <= 72 &&
    /[a-z]/.test(value) && /[A-Z]/.test(value) && /\d/.test(value) && /[^A-Za-z0-9]/.test(value);
}

// 1. 환경변수 확인
const url = process.env.NEXT_PUBLIC_SUPABASE_URL;
const serviceKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
if (!url || !serviceKey) {
  console.error("NEXT_PUBLIC_SUPABASE_URL 과 SUPABASE_SERVICE_ROLE_KEY 가 필요합니다.");
  process.exit(1);
}
for (const account of ACCOUNTS) {
  if (!strongPassword(process.env[account.passwordEnv])) {
    console.error(`${account.passwordEnv}: 대소문자·숫자·특수문자를 포함한 12~72자 비밀번호가 필요합니다.`);
    process.exit(1);
  }
}

const supabase = createClient(url, serviceKey, {
  auth: { autoRefreshToken: false, persistSession: false, detectSessionInUrl: false },
});

// 2. 기존 계정 조회 (시연 계정만 찾으면 되므로 첫 1000명까지 확인)
const { data: list, error: listError } = await supabase.auth.admin.listUsers({ page: 1, perPage: 1000 });
if (listError) {
  console.error("계정 목록을 불러오지 못했습니다:", listError.message);
  process.exit(1);
}

// 3. 계정 생성 또는 비밀번호·역할 갱신 (역할은 app_metadata 에만 둔다)
for (const account of ACCOUNTS) {
  const password = process.env[account.passwordEnv];
  const existing = list.users.find((user) => user.email?.toLowerCase() === account.email);
  const { error } = existing
    ? await supabase.auth.admin.updateUserById(existing.id, {
        password, email_confirm: true, app_metadata: { ...existing.app_metadata, role: account.role },
      })
    : await supabase.auth.admin.createUser({
        email: account.email, password, email_confirm: true, app_metadata: { role: account.role },
      });
  if (error) {
    console.error(`${account.email} 처리 실패:`, error.message);
    process.exitCode = 1;
  } else {
    console.log(`${account.email} (${account.role}) ${existing ? "갱신" : "생성"} 완료`);
  }
}
