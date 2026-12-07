import { authMode, getSession } from "@/lib/auth/session";
import { createClient } from "@/lib/supabase/server";

export const dynamic = "force-dynamic";

// 복귀 시 인증 유효성만 확인한다. 사용자 정보나 보고서를 응답에 포함하지 않는다.
export async function GET() {
  const respond = (status: number) => new Response(null, {
    status, headers: { "Cache-Control": "private, no-store" },
  });
  try {
    const mode = authMode();
    if (mode === "demo") return respond((await getSession()) ? 204 : 401);
    if (mode !== "supabase") return respond(503);
    const supabase = await createClient();
    const { data, error } = await supabase.auth.getUser();
    // 인증 제공기관 장애·네트워크·요청 제한을 로그인 해제로 오인하지 않는다.
    if (error) return respond([400, 401, 403].includes(error.status ?? 0) ? 401 : 503);
    if (!data.user || (data.user.banned_until && new Date(data.user.banned_until).getTime() > Date.now())) return respond(401);
    return respond(204);
  } catch {
    return respond(503);
  }
}
