/* 관리자 회원 관리 화면
 * 입력: 검색 조건, lib/auth/member_action.ts
 * 출력: 회원 목록 및 관리 폼
 * 주의: 본인 계정과 조회 불가 계정의 관리 버튼을 제한한다.
 */
import Link from "next/link";
import { requireAdmin } from "@/lib/auth/session";
import {
  getMembers,
  manageMember,
} from "@/lib/auth/member_action";

type SearchParams = {
  q?: string;
  role?: string;
  result?: string;
  page?: string;
};

// 관리자 회원 관리 화면를 표시한다.
export default async function Page({
  searchParams,
}: {
  searchParams: Promise<SearchParams>;
}) {
  // 1. 관리자 인증 확인
  const session = await requireAdmin();
  const params = await searchParams;

  if (session.demo) {
    return <p>실제 Supabase 관리자 계정으로 로그인해 주세요.</p>;
  }

  // 2. 검색 조건과 페이지 번호 정리
  const keyword = (params.q ?? "").slice(0, 100);
  const role = params.role ?? "all";

  const page = Math.min(
    100000,
    Math.max(1, parseInt(params.page ?? "1", 10) || 1)
  );

  // 3. 회원 조회 및 페이지 이동 주소 생성
  const { members, currentUserId, total, pageSize } =
    await getMembers(keyword, role, page);

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  // 검색 조건을 유지한 페이지 이동 주소를 만든다.
  function pageUrl(nextPage: number) {
    const query = new URLSearchParams({
      q: keyword,
      role,
      page: String(nextPage),
    });

    return `/protected/admin?${query.toString()}`;
  }

  return (
    <div className="space-y-8">

      <header>
        <h1 className="text-3xl font-bold">회원 관리</h1>

        <p className="mt-2 text-sm text-muted-foreground">
          사용자 및 관리자 계정을 관리합니다.
        </p>

        <Link
          href="/protected/admin/datasets"
          className="mt-4 inline-block rounded-md border px-4 py-2 text-sm"
        >
          데이터 관리 →
        </Link>
      </header>

      {params.result && (
        <div className="rounded-lg border p-4 text-sm">
          {params.result === "success"
            ? "정상적으로 처리되었습니다."
            : "처리하지 못했습니다. 계정 정보를 확인해 주세요."}
        </div>
      )}

      <section className="rounded-2xl border bg-card p-6">

        <p className="text-sm text-muted-foreground">
          조회된 회원
        </p>

        <p className="mt-2 text-3xl font-bold">
          {total}명
        </p>

      </section>

      <section className="rounded-2xl border bg-card p-6">

        <form
          method="GET"
          action="/protected/admin"
          className="mb-6 flex flex-wrap gap-3"
        >
          <input
            type="text"
            name="q"
            placeholder="이메일 검색"
            defaultValue={keyword}
            className="min-w-0 flex-1 rounded-md border bg-background px-4 py-2 text-sm"
          />

          <select
            name="role"
            defaultValue={role}
            className="rounded-md border bg-background px-4 py-2 text-sm"
          >
            <option value="all">전체 권한</option>
            <option value="user">사용자</option>
            <option value="admin">관리자</option>
          </select>

          <button
            type="submit"
            className="rounded-md bg-primary px-5 py-2 text-sm text-primary-foreground"
          >
            검색
          </button>

          <Link
            href="/protected/admin"
            className="rounded-md border px-5 py-2 text-sm"
          >
            초기화
          </Link>
        </form>

        <div className="overflow-x-auto">

          <table className="w-full text-left text-sm">

            <thead>
              <tr className="border-b text-muted-foreground">
                <th className="p-3">이메일</th>
                <th className="p-3">권한</th>
                <th className="p-3">가입일</th>
                <th className="p-3">상태</th>
                <th className="p-3">권한 변경</th>
                <th className="p-3">계정 관리</th>
              </tr>
            </thead>

            <tbody>
              {members.map((member) => {

                const isSelf = member.id === currentUserId;
                const unavailable =
                  isSelf || member.status === "unknown";

                return (
                  <tr key={member.id} className="border-b">

                    <td className="p-3">
                      {member.email ?? "-"}
                      {isSelf && (
                        <span className="ml-2 text-xs text-muted-foreground">
                          (본인)
                        </span>
                      )}
                    </td>

                    <td className="p-3">
                      <span className="rounded-md border px-2 py-1 text-xs">
                        {member.role === "admin"
                          ? "관리자"
                          : "사용자"}
                      </span>
                    </td>

                    <td className="whitespace-nowrap p-3">
                      {new Date(
                        member.created_at
                      ).toLocaleDateString("ko-KR", {
                        timeZone: "Asia/Seoul",
                      })}
                    </td>

                    <td className="p-3">
                      {member.status === "banned" ? (
                        <span className="text-red-500">
                          이용 정지
                        </span>
                      ) : member.status === "active" ? (
                        <span className="text-green-600">
                          정상
                        </span>
                      ) : (
                        <span className="text-muted-foreground">
                          확인 불가
                        </span>
                      )}
                    </td>

                    <td className="p-3">
                      <form action={manageMember}>

                        <input
                          type="hidden"
                          name="id"
                          value={member.id}
                        />

                        <button
                          type="submit"
                          name="action"
                          value={
                            member.role === "admin"
                              ? "demote"
                              : "promote"
                          }
                          disabled={unavailable}
                          className="whitespace-nowrap rounded-md border px-3 py-1.5 disabled:opacity-40"
                        >
                          {member.role === "admin"
                            ? "사용자로 변경"
                            : "관리자로 변경"}
                        </button>

                      </form>
                    </td>

                    <td className="p-3">

                      <div className="flex flex-wrap gap-2">

                        <form action={manageMember}>

                          <input
                            type="hidden"
                            name="id"
                            value={member.id}
                          />

                          <button
                            type="submit"
                            name="action"
                            value={
                              member.status === "banned"
                                ? "unban"
                                : "ban"
                            }
                            disabled={unavailable}
                            className="whitespace-nowrap rounded-md border px-3 py-1.5 disabled:opacity-40"
                          >
                            {member.status === "banned"
                              ? "정지 해제"
                              : "이용 정지"}
                          </button>

                        </form>

                        <details className="text-sm">

                          <summary className="cursor-pointer rounded-md border px-3 py-1.5 text-red-500">
                            삭제
                          </summary>

                          <form
                            action={manageMember}
                            className="mt-2 space-y-2"
                          >
                            <input
                              type="hidden"
                              name="id"
                              value={member.id}
                            />

                            <input
                              type="hidden"
                              name="action"
                              value="delete"
                            />

                            <label className="flex items-center gap-2">
                              <input
                                type="checkbox"
                                name="confirmDelete"
                                value="yes"
                                required
                                disabled={unavailable}
                              />
                              영구 삭제 확인
                            </label>

                            <button
                              type="submit"
                              disabled={unavailable}
                              className="rounded-md bg-red-600 px-3 py-1.5 text-white disabled:opacity-40"
                            >
                              삭제 확정
                            </button>

                          </form>

                        </details>

                      </div>

                    </td>

                  </tr>
                );
              })}

              {members.length === 0 && (
                <tr>
                  <td
                    colSpan={6}
                    className="p-10 text-center text-muted-foreground"
                  >
                    조회된 회원이 없습니다.
                  </td>
                </tr>
              )}

            </tbody>

          </table>

        </div>

        <div className="mt-6 flex items-center justify-center gap-4">

          {page > 1 && (
            <Link
              href={pageUrl(page - 1)}
              className="rounded-md border px-3 py-2 text-sm"
            >
              이전
            </Link>
          )}

          <span className="text-sm">
            {page} / {totalPages}
          </span>

          {page < totalPages && (
            <Link
              href={pageUrl(page + 1)}
              className="rounded-md border px-3 py-2 text-sm"
            >
              다음
            </Link>
          )}

        </div>

      </section>

    </div>
  );
}