/* 공통 튜토리얼 단계 컴포넌트
 * 입력: 제목과 하위 콘텐츠
 * 출력: 단계별 안내 UI
 * 주의: 전달된 콘텐츠를 그대로 표시한다.
 */
import { Checkbox } from "../ui/checkbox";

// 튜토리얼 제목과 내용을 표시한다.
export function TutorialStep({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <li className="relative">
      <Checkbox
        id={title}
        name={title}
        className={`absolute top-[3px] mr-2 peer`}
      />
      <label
        htmlFor={title}
        className={`relative text-base text-foreground peer-checked:line-through font-medium`}
      >
        <span className="ml-8">{title}</span>
        <div
          className={`ml-8 text-sm peer-checked:line-through font-normal text-muted-foreground`}
        >
          {children}
        </div>
      </label>
    </li>
  );
}
