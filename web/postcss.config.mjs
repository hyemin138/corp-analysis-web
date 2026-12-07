/* PostCSS 빌드 설정
 * 입력: Tailwind CSS 및 Autoprefixer
 * 출력: CSS 처리 설정
 * 주의: 기존 플러그인 순서를 유지한다.
 */
/** @type {import('postcss-load-config').Config} */
const config = {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
};

export default config;
