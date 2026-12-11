-- 03. 회원 역할 동기화: private.tw_is_admin(), profiles 동기화 트리거
-- 출처: Supabase 프로젝트 company-dashboard 의 public 스키마를 2026-12-12 카탈로그 조회로 내보냄
-- 데이터(행)는 포함하지 않는다. 실행 순서: 01 → 02 → 03 → 04 → 05

-- 역할의 기준은 auth.users.raw_app_meta_data->>'role' (서버에서만 변경 가능)이다.
-- public.profiles.role 은 관리자 화면 조회용 사본이며 아래 트리거가 가입·수정 시 맞춘다.
create schema if not exists private;
revoke all on schema private from public, anon, authenticated;
grant usage on schema private to authenticated;

CREATE OR REPLACE FUNCTION private.tw_is_admin()
 RETURNS boolean
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO ''
AS $function$
    SELECT EXISTS (
        SELECT 1
        FROM auth.users
        WHERE id = auth.uid()
          AND raw_app_meta_data->>'role' = 'admin'
    );
$function$
;

CREATE OR REPLACE FUNCTION public.sync_account_profile()
 RETURNS trigger
 LANGUAGE plpgsql
 SECURITY DEFINER
 SET search_path TO ''
AS $function$
BEGIN
    INSERT INTO public.profiles (
        id, email, role, created_at
    )
    VALUES (
        NEW.id,
        NEW.email,
        CASE
            WHEN NEW.raw_app_meta_data->>'role' = 'admin'
            THEN 'admin'
            ELSE 'user'
        END,
        NEW.created_at
    )
    ON CONFLICT (id) DO UPDATE
    SET email = EXCLUDED.email,
        role = EXCLUDED.role,
        updated_at = NOW();

    RETURN NEW;
END;
$function$
;

drop trigger if exists sync_account_profile_trigger on auth.users;
create trigger sync_account_profile_trigger
  after insert or update on auth.users
  for each row execute function public.sync_account_profile();
