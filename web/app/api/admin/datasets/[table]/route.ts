/* 관리자 데이터 CSV 내보내기
 * 입력: 관리자 세션, 테이블 이름
 * 출력: 테이블 전체 CSV(UTF-8 BOM)
 * 주의: 허용 목록 테이블만 내보낸다. 관리자가 아니면 403.
 */
import { NextResponse } from "next/server";
import { getDataAdminClient, toCsv } from "@/lib/admin/data-admin";
import { findDataTable } from "@/lib/admin/data-tables";

const PAGE = 1000;

// 테이블을 1,000행씩 모두 읽어 CSV로 내려준다.
export async function GET(_req: Request, { params }: { params: Promise<{ table: string }> }) {
  const ctx = await getDataAdminClient();
  if (!ctx) return NextResponse.json({ error: "forbidden" }, { status: 403 });

  const table = findDataTable((await params).table);
  if (!table) return NextResponse.json({ error: "not_found" }, { status: 404 });

  const rows: Record<string, unknown>[] = [];
  for (let from = 0; ; from += PAGE) {
    const { data, error } = await ctx.admin
      .from(table.name)
      .select("*")
      .order(table.primaryKey[0])
      .range(from, from + PAGE - 1);
    if (error) return NextResponse.json({ error: "query_failed" }, { status: 500 });
    rows.push(...(data ?? []));
    if (!data || data.length < PAGE) break;
  }

  const stamp = new Date().toISOString().slice(0, 10);
  return new NextResponse(toCsv(rows), {
    headers: {
      "Content-Type": "text/csv; charset=utf-8",
      "Content-Disposition": `attachment; filename="${table.name}_${stamp}.csv"`,
      "Cache-Control": "no-store",
    },
  });
}
