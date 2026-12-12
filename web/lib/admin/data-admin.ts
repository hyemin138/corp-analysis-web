/* 관리자 데이터 관리용 서버 전용 클라이언트와 CSV 도구
 * 입력: 관리자 세션, SUPABASE_SERVICE_ROLE_KEY
 * 출력: 서비스 롤 클라이언트, CSV 변환 함수
 * 주의: 서버에서만 import한다. 매 호출마다 최신 관리자 권한과 정지 상태를 다시 확인한다.
 */
import "server-only";
import { createClient } from "@supabase/supabase-js";
import { createClient as createServerClient } from "@/lib/supabase/server";

// 현재 사용자가 정지되지 않은 관리자인지 확인하고 서비스 롤 클라이언트를 만든다. 아니면 null.
export async function getDataAdminClient() {
  const supabase = await createServerClient();
  const { data, error } = await supabase.auth.getUser();
  if (error || !data.user || data.user.app_metadata?.role !== "admin") return null;

  const serviceKey = process.env.SUPABASE_SERVICE_ROLE_KEY;
  if (!serviceKey) throw new Error("Supabase 서비스 롤 키가 설정되지 않았습니다.");

  const admin = createClient(process.env.NEXT_PUBLIC_SUPABASE_URL!, serviceKey, {
    auth: { autoRefreshToken: false, persistSession: false, detectSessionInUrl: false },
  });

  const { data: current } = await admin.auth.admin.getUserById(data.user.id);
  const user = current?.user;
  const banned = user?.banned_until && new Date(user.banned_until).getTime() > Date.now();
  if (!user || user.app_metadata?.role !== "admin" || banned) return null;

  return { admin, userId: user.id };
}

// 값 하나를 CSV 칸으로 바꾼다. 쉼표·따옴표·줄바꿈이 있으면 따옴표로 감싼다.
function csvCell(value: unknown): string {
  if (value === null || value === undefined) return "";
  const text = typeof value === "object" ? JSON.stringify(value) : String(value);
  return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}

// 행 배열을 CSV 문자열로 바꾼다. 엑셀에서 한글이 깨지지 않도록 BOM을 붙인다.
export function toCsv(rows: Record<string, unknown>[]): string {
  if (rows.length === 0) return "﻿";
  const columns = Object.keys(rows[0]);
  const lines = [columns.map(csvCell).join(",")];
  for (const row of rows) lines.push(columns.map((c) => csvCell(row[c])).join(","));
  return "﻿" + lines.join("\r\n") + "\r\n";
}

// CSV 문자열을 헤더와 행 객체 배열로 바꾼다. 빈 칸은 null로 둔다.
export function parseCsv(text: string): { header: string[]; rows: Record<string, string | null>[] } {
  const src = text.replace(/^﻿/, "");
  const records: string[][] = [];
  let field = "";
  let record: string[] = [];
  let quoted = false;

  for (let i = 0; i < src.length; i++) {
    const ch = src[i];
    if (quoted) {
      if (ch === '"' && src[i + 1] === '"') { field += '"'; i++; }
      else if (ch === '"') quoted = false;
      else field += ch;
    } else if (ch === '"') quoted = true;
    else if (ch === ",") { record.push(field); field = ""; }
    else if (ch === "\n" || ch === "\r") {
      if (ch === "\r" && src[i + 1] === "\n") i++;
      record.push(field); field = "";
      if (record.some((v) => v !== "")) records.push(record);
      record = [];
    } else field += ch;
  }
  record.push(field);
  if (record.some((v) => v !== "")) records.push(record);

  const [header = [], ...body] = records;
  const rows = body.map((cells) =>
    Object.fromEntries(header.map((name, i) => [name, cells[i] === undefined || cells[i] === "" ? null : cells[i]]))
  );
  return { header: header.map((h) => h.trim()), rows };
}
