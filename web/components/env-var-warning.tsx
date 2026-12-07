/* 환경변수 설정 안내
 * 입력: 환경변수 설정 여부를 확인하는 상위 화면
 * 출력: 설정 안내 UI
 * 주의: 실제 키 값은 노출하지 않는다.
 */
import { Badge } from "./ui/badge";
import { Button } from "./ui/button";

// 환경변수 설정 안내를 표시한다.
export function EnvVarWarning() {
  return (
    <div className="flex gap-4 items-center">
      <Badge variant={"outline"} className="font-normal">
        Supabase environment variables required
      </Badge>
      <div className="flex gap-2">
        <Button size="sm" variant={"outline"} disabled>
          Sign in
        </Button>
        <Button size="sm" variant={"default"} disabled>
          Sign up
        </Button>
      </div>
    </div>
  );
}
