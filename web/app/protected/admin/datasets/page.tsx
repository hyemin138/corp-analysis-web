/* 관리자 데이터 관리 화면
 * 입력: 선택 테이블·페이지, lib/admin/*
 * 출력: 테이블별 행 수, 미리보기, CSV 내보내기·업로드 폼
 * 주의: 관리자만 접근한다. 업로드는 기본키 기준 덮어쓰기이며 삭제는 하지 않는다.
 */
import Link from "next/link";
import { redirect } from "next/navigation";
import { requireAdmin } from "@/lib/auth/session";
import { getDataAdminClient } from "@/lib/admin/data-admin";
import { uploadTableCsv } from "@/lib/admin/data-actions";
import { DATA_TABLES, findDataTable } from "@/lib/admin/data-tables";

type SearchParams = { table?: string; page?: string; result?: string; done?: string; cols?: string };

const PAGE_SIZE = 20;
const AREA_LABEL = { A: "A 회사", B: "B 고객산업", C: "C 외부환경" } as const;

const RESULT_TEXT: Record<string, string> = {
  success: "업로드를 반영했습니다.",
  invalid: "테이블 또는 파일을 확인해 주세요.",
  too_large: "파일이 5MB를 넘습니다.",
  missing_key: "기본키 열이 CSV에 없습니다",
  empty: "CSV에 데이터 행이 없습니다.",
  bad_columns: "테이블에 없는 열 이름이 CSV에 있습니다.",
  failed: "업로드 중 오류가 났습니다. 형식(숫자·날짜)을 확인해 주세요.",
};

// 관리자 데이터 관리 화면을 표시한다.
export default async function Page({ searchParams }: { searchParams: Promise<SearchParams> }) {
  // 1. 관리자 인증 확인
  const session = await requireAdmin();
  if (session.demo) return <p>실제 Supabase 관리자 계정으로 로그인해 주세요.</p>;
  const ctx = await getDataAdminClient();
  if (!ctx) redirect("/auth/admin");

  const params = await searchParams;
  const selected = findDataTable(params.table) ?? DATA_TABLES[0];
  const page = Math.min(100000, Math.max(1, parseInt(params.page ?? "1", 10) || 1));

  // 2. 전체 테이블 행 수 조회
  const counts = await Promise.all(
    DATA_TABLES.map(async (t) => {
      const { count } = await ctx.admin.from(t.name).select("*", { count: "exact", head: true });
      return [t.name, count ?? 0] as const;
    })
  );
  const countOf = Object.fromEntries(counts);

  // 3. 선택 테이블 미리보기
  const from = (page - 1) * PAGE_SIZE;
  const { data: rows, error } = await ctx.admin
    .from(selected.name)
    .select("*")
    .order(selected.primaryKey[0])
    .range(from, from + PAGE_SIZE - 1);
  const columns = rows?.[0] ? Object.keys(rows[0]) : [];
  const totalPages = Math.max(1, Math.ceil((countOf[selected.name] ?? 0) / PAGE_SIZE));
  const url = (p: number) => `/protected/admin/datasets?table=${selected.name}&page=${p}`;

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold">데이터 관리</h1>
          <p className="mt-2 text-sm text-muted-foreground">
            분석 테이블 {DATA_TABLES.length}개의 행 수를 확인하고, 미리보기·CSV 내보내기·CSV 업로드를 합니다.
          </p>
        </div>
        <Link href="/protected/admin" className="rounded-md border px-4 py-2 text-sm">회원 관리로</Link>
      </header>

      {params.result && (
        <div className="rounded-lg border p-4 text-sm">
          {RESULT_TEXT[params.result] ?? "처리하지 못했습니다."}
          {params.cols && `: ${params.cols}`}
          {params.done && ` (반영 ${Number(params.done).toLocaleString()}행)`}
        </div>
      )}

      <div className="grid gap-6 lg:grid-cols-[280px_1fr]">
        {/* 테이블 목록 */}
        <nav className="space-y-5 rounded-2xl border bg-card p-4 text-sm">
          {(["A", "B", "C"] as const).map((area) => (
            <div key={area}>
              <p className="mb-2 font-semibold">{AREA_LABEL[area]}</p>
              <ul className="space-y-1">
                {DATA_TABLES.filter((t) => t.area === area).map((t) => (
                  <li key={t.name}>
                    <Link
                      href={`/protected/admin/datasets?table=${t.name}`}
                      aria-current={t.name === selected.name ? "page" : undefined}
                      className={`flex justify-between rounded-md px-2 py-1 ${t.name === selected.name ? "bg-muted font-semibold" : "hover:bg-muted"}`}
                    >
                      <span>{t.label}</span>
                      <span className="text-muted-foreground">{(countOf[t.name] ?? 0).toLocaleString()}</span>
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </nav>

        <section className="min-w-0 space-y-6">
          {/* 선택 테이블 정보와 내보내기 */}
          <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border bg-card p-5">
            <div>
              <p className="text-lg font-semibold">{selected.label} <code className="text-sm text-muted-foreground">{selected.name}</code></p>
              <p className="text-sm text-muted-foreground">
                {(countOf[selected.name] ?? 0).toLocaleString()}행 · 기본키 {selected.primaryKey.join(", ")}
              </p>
            </div>
            <a href={`/api/admin/datasets/${selected.name}`} className="rounded-md bg-primary px-4 py-2 text-sm text-primary-foreground">
              CSV 내보내기
            </a>
          </div>

          {/* 미리보기 */}
          <div className="overflow-x-auto rounded-2xl border bg-card">
            {error ? (
              <p className="p-5 text-sm">데이터를 불러오지 못했습니다.</p>
            ) : (
              <table className="w-full whitespace-nowrap text-left text-xs">
                <thead>
                  <tr className="border-b text-muted-foreground">
                    {columns.map((c) => <th key={c} className="p-2">{c}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {(rows ?? []).map((row, i) => (
                    <tr key={i} className="border-b last:border-0">
                      {columns.map((c) => (
                        <td key={c} className="max-w-[240px] truncate p-2">{row[c] === null ? "—" : String(row[c])}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            )}
          </div>
          <div className="flex items-center justify-center gap-3 text-sm">
            {page > 1 && <Link href={url(page - 1)} className="rounded-md border px-3 py-1">이전</Link>}
            <span>{page} / {totalPages}</span>
            {page < totalPages && <Link href={url(page + 1)} className="rounded-md border px-3 py-1">다음</Link>}
          </div>

          {/* CSV 업로드 */}
          <form action={uploadTableCsv} className="space-y-3 rounded-2xl border bg-card p-5">
            <input type="hidden" name="table" value={selected.name} />
            <p className="font-semibold">CSV 업로드</p>
            <p className="text-sm text-muted-foreground">
              첫 줄은 열 이름이어야 하고 기본키 열({selected.primaryKey.join(", ")})이 꼭 있어야 합니다. 같은 기본키의 행은 덮어쓰고,
              새 기본키는 추가합니다. CSV에 없는 기존 행은 지우지 않습니다. 최대 5MB.
            </p>
            <div className="flex flex-wrap gap-3">
              <input type="file" name="file" accept=".csv,text/csv" required className="text-sm" />
              <button type="submit" className="rounded-md bg-primary px-5 py-2 text-sm text-primary-foreground">업로드</button>
            </div>
          </form>
        </section>
      </div>
    </div>
  );
}
