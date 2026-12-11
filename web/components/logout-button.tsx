/* Supabase 로그아웃 버튼
 * 입력: 현재 로그인 세션
 * 출력: 로그아웃 및 로그인 화면 이동
 * 주의: 기존 인증 흐름을 유지한다.
 */
"use client";

import { createClient } from "@/lib/supabase/client";
import { Button } from "@/components/ui/button";
import { useRouter } from "next/navigation";
import { notifySessionChange } from '@/lib/auth/session-probe';

// 로그아웃 버튼을 표시한다.
export function LogoutButton() {
  const router = useRouter();

  // 로그인 세션을 종료하고 로그인 화면으로 이동한다.
  const logout = async () => {
    notifySessionChange();
    const supabase = createClient();
    await supabase.auth.signOut();
    router.push("/auth/login");
  };

  return <Button onClick={logout}>Logout</Button>;
}
