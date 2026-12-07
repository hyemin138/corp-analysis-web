/* 관리자 회원 목록 조회와 계정 관리
 * 입력: 관리자 세션, profiles, 관리 폼
 * 출력: 회원 목록 또는 계정 변경 결과
 * 주의: 관리자 권한을 재확인하고 본인 계정 변경을 막는다.
 */
"use server";

import { createClient } from "@supabase/supabase-js";
import { createClient as createServerClient } from "@/lib/supabase/server";
import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

// 현재 관리자 권한을 재검증한 뒤 서버 관리자 클라이언트를 만든다.
async function getMemberAdminClient() {
    // 1. 현재 세션과 관리자 권한 확인
    const supabase = await createServerClient();

    const { data, error } = await supabase.auth.getUser();

    if (
        error ||
        !data.user ||
        data.user.app_metadata?.role !== "admin"
    ) {
        redirect("/auth/admin");
    }

    // 2. 서버 전용 관리자 클라이언트 생성
    const serviceKey = process.env.SUPABASE_SERVICE_ROLE_KEY;

    if (!serviceKey) {
        throw new Error("Supabase 서비스 롤 키가 설정되지 않았습니다.");
    }

    const admin = createClient(
        process.env.NEXT_PUBLIC_SUPABASE_URL!,
        serviceKey,
        {
            auth: {
                autoRefreshToken: false,
                persistSession: false,
                detectSessionInUrl: false,
            },
        }
    );

    // 3. 최신 관리자 권한 및 정지 상태 확인
    const { data: current, error: currentError } =
        await admin.auth.admin.getUserById(data.user.id);

    if (
        currentError ||
        !current.user ||
        current.user.app_metadata?.role !== "admin" ||
        (
            current.user.banned_until &&
            new Date(current.user.banned_until).getTime() > Date.now()
        )
    ) {
        redirect("/auth/admin");
    }

    return {
        admin,
        currentUserId: data.user.id,
    };
}

// 대상 회원의 권한 변경, 정지, 해제, 삭제를 처리한다.
export async function manageMember(formData: FormData) {
    const { admin, currentUserId } =
        await getMemberAdminClient();

    // 1. 대상 회원과 관리 요청 검증
    const id = String(formData.get("id") ?? "");
    const action = String(formData.get("action") ?? "");

    const uuidPattern =
        /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

    if (!uuidPattern.test(id) || id === currentUserId) {
        redirect("/protected/admin?result=invalid");
    }

    const { data: target, error: targetError } =
        await admin.auth.admin.getUserById(id);

    if (targetError || !target.user) {
        redirect("/protected/admin?result=failed");
    }

    // 2. 요청에 맞는 계정 관리 실행
    let error;

    switch (action) {
        case "promote":
        case "demote": {
            const result = await admin.auth.admin.updateUserById(id, {
                app_metadata: {
                    ...target.user.app_metadata,
                    role: action === "promote" ? "admin" : "user",
                },
            });

            error = result.error;
            break;
        }

        case "ban": {
            const result = await admin.auth.admin.updateUserById(id, {
                ban_duration: "876000h",
            });

            error = result.error;
            break;
        }

        case "unban": {
            const result = await admin.auth.admin.updateUserById(id, {
                ban_duration: "none",
            });

            error = result.error;
            break;
        }

        case "delete": {
            if (formData.get("confirmDelete") !== "yes") {
                redirect("/protected/admin?result=invalid");
            }

            const result = await admin.auth.admin.deleteUser(id);

            error = result.error;
            break;
        }

        default:
            redirect("/protected/admin?result=invalid");
    }

    // 3. 처리 결과 확인 및 목록 갱신
    if (error) {
        console.error("Member management failed:", error.message);
        redirect("/protected/admin?result=failed");
    }

    revalidatePath("/protected/admin");
    redirect("/protected/admin?result=success");
}

// 검색 조건과 페이지에 맞는 회원 정보 및 이용 상태를 조회한다.
export async function getMembers(
    keyword: string,
    role: string,
    page: number
) {
    const { admin, currentUserId } =
        await getMemberAdminClient();

    // 1. 페이지 범위와 검색 조건 설정
    const pageSize = 20;
    const start = (page - 1) * pageSize;

    let query = admin
        .from("profiles")
        .select("id, email, role, created_at", {
            count: "exact",
        });

    if (keyword.trim()) {
        query = query.ilike("email", `%${keyword.trim()}%`);
    }

    if (role === "user" || role === "admin") {
        query = query.eq("role", role);
    }

    // 2. profiles 목록 조회
    const { data, error, count } = await query
        .order("created_at", { ascending: false })
        .order("id")
        .range(start, start + pageSize - 1);

    if (error) {
        throw new Error("회원 정보를 불러오지 못했습니다.");
    }

    // 3. 인증 사용자 상태 결합
    const members = await Promise.all(
        (data ?? []).map(async (profile) => {
            const { data: authData, error: authError } =
                await admin.auth.admin.getUserById(profile.id);

            const bannedUntil = authData?.user?.banned_until;

            return {
                ...profile,
                status:
                    authError || !authData?.user
                        ? "unknown"
                        : bannedUntil &&
                            new Date(bannedUntil).getTime() > Date.now()
                            ? "banned"
                            : "active",
            };
        })
    );

    return {
        members,
        currentUserId,
        total: count ?? 0,
        pageSize,
    };
}