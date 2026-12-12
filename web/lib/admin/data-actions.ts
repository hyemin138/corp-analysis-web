/* 관리자 데이터 업로드(업서트)
 * 입력: 관리자 세션, 대상 테이블 이름, CSV 파일
 * 출력: 처리 결과를 담은 관리자 데이터 화면으로 이동
 * 주의: 허용 목록 테이블만, 기본키 열이 모두 있는 CSV만 받는다. 기존 행은 기본키 기준으로 덮어쓰고 삭제는 하지 않는다.
 */
"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { getDataAdminClient, parseCsv } from "@/lib/admin/data-admin";
import { findDataTable } from "@/lib/admin/data-tables";

const MAX_BYTES = 5 * 1024 * 1024;
const CHUNK = 500;

// CSV를 검증해 대상 테이블에 기본키 기준으로 업서트한다.
export async function uploadTableCsv(formData: FormData) {
  const ctx = await getDataAdminClient();
  if (!ctx) redirect("/auth/admin");

  // 1. 대상 테이블과 파일 검증
  const table = findDataTable(String(formData.get("table") ?? ""));
  const file = formData.get("file");
  const back = (result: string, extra = "") =>
    redirect(`/protected/admin/datasets?table=${table?.name ?? ""}&result=${result}${extra}`);

  if (!table || !(file instanceof File) || file.size === 0) back("invalid");
  if ((file as File).size > MAX_BYTES) back("too_large");

  // 2. CSV 해석과 기본키 열 확인
  const { header, rows } = parseCsv(await (file as File).text());
  const missing = table!.primaryKey.filter((key) => !header.includes(key));
  if (missing.length > 0) back("missing_key", `&cols=${encodeURIComponent(missing.join(","))}`);
  if (rows.length === 0) back("empty");

  // 3. 열 이름이 실제 테이블과 맞는지 1행으로 미리 확인
  const probe = await ctx!.admin.from(table!.name).select(header.map((h) => `"${h}"`).join(",")).limit(1);
  if (probe.error) back("bad_columns");

  // 4. 500행씩 업서트
  let done = 0;
  for (let i = 0; i < rows.length; i += CHUNK) {
    const { error } = await ctx!.admin
      .from(table!.name)
      .upsert(rows.slice(i, i + CHUNK), { onConflict: table!.primaryKey.join(",") });
    if (error) back("failed", `&done=${done}`);
    done += Math.min(CHUNK, rows.length - i);
  }

  revalidatePath("/protected/admin/datasets");
  back("success", `&done=${done}`);
}
