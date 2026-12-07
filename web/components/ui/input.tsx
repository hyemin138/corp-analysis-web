/* 입력창 UI 컴포넌트
 * 입력: 컴포넌트 속성 및 공통 스타일
 * 출력: 재사용 UI
 * 주의: 기존 접근성 속성과 스타일을 유지한다.
 */
import * as React from "react";

import { cn } from "@/lib/utils";

// 입력창과 전달된 속성을 연결한다.
const Input = React.forwardRef<HTMLInputElement, React.ComponentProps<"input">>(
  ({ className, type, ...props }, ref) => {
    return (
      <input
        type={type}
        className={cn(
          "flex h-9 w-full rounded-md border border-input bg-transparent px-3 py-1 text-base shadow-sm transition-colors file:border-0 file:bg-transparent file:text-sm file:font-medium file:text-foreground placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring disabled:cursor-not-allowed disabled:opacity-50 md:text-sm",
          className,
        )}
        ref={ref}
        {...props}
      />
    );
  },
);
Input.displayName = "Input";

export { Input };
