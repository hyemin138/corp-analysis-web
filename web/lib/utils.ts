/* 공통 클래스 병합 및 환경변수 확인
 * 입력: CSS 클래스, 공개 환경변수
 * 출력: 병합 클래스와 설정 여부
 * 주의: 키 값 자체는 표시하지 않는다.
 */
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

// 조건부 CSS 클래스와 Tailwind 클래스를 병합한다.
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

// 공개 환경변수의 설정 여부를 확인한다.
export const hasEnvVars =
  process.env.NEXT_PUBLIC_SUPABASE_URL &&
  process.env.NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY;
