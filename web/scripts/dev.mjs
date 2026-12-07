/* 로컬 Next.js 개발 서버 실행
 * 입력: node_modules/next, 명령행 옵션
 * 출력: 개발 서버 프로세스
 * 주의: 데모 비밀값은 실행 시 생성한다.
 */
import { randomBytes } from "node:crypto";
import { spawn } from "node:child_process";
import { fileURLToPath } from "node:url";
const next = fileURLToPath(new URL("../node_modules/next/dist/bin/next", import.meta.url));
const child = spawn(process.execPath, [next, "dev", ...process.argv.slice(2), ...(process.argv.slice(2).some(a => a === "--hostname" || a === "-H" || a.startsWith("--hostname=")) ? [] : ["--hostname", "127.0.0.1"])], {
  stdio: "inherit", env: { ...process.env, TW_DEMO_SECRET: randomBytes(32).toString("hex") },
});
for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => child.kill(signal));
child.on("exit", code => { process.exitCode = code ?? 0; });
child.on("error", error => { console.error(error.message); process.exitCode = 1; });
