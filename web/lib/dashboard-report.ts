import { readFile } from "node:fs/promises";
import path from "node:path";

type ReportAssets = { html: string; pdf: Buffer };
let pending: Promise<ReportAssets> | undefined;

// 배포에 포함된 고정 보고서만 재사용한다. 인증 결과나 사용자 데이터는 저장하지 않는다.
export function readReportAssets(): Promise<ReportAssets> {
  const load = async () => {
    const original = await readFile(path.join(process.cwd(), "features/dashboard/report/report.html"), "utf8");
    const pdfTag = /(<script id="tgl-research-pdf"[^>]*>)([\s\S]*?)(<\/script>)/;
    const initTag = /(<script id="tgl-research-pdf-init"[^>]*>)[\s\S]*?(<\/script>)/;
    const encoded = original.match(pdfTag)?.[2].trim();
    if (!encoded || !initTag.test(original)) throw new Error("Invalid report package");
    const pdf = Buffer.from(encoded, "base64");
    if (pdf.subarray(0, 5).toString() !== "%PDF-") throw new Error("Invalid report PDF");
    // PDF 링크·다운로드 기능을 보존하고 최초 화면에서 쓰지 않는 바이트만 별도 인증 경로로 옮긴다.
    let html = original.replace(pdfTag, "$1$3").replace(initTag, (_match, open, close) =>
      open + 'document.querySelectorAll("[data-tgl-report]").forEach(a=>a.href="/api/dashboard-report/pdf");' + close);
    // C 자료는 모두 같은 응답에 보존하되 A·B·D의 실제 초기화를 먼저 실행한다.
    const dataTag = /<script id="taewoong-offline-data"[^>]*>[\s\S]*?<\/script>/;
    const cCodeTag = /<script id="tgl-code-C"[^>]*>[\s\S]*?<\/script>/;
    const data = html.match(dataTag)?.[0];
    const cCode = html.match(cCodeTag)?.[0];
    const boot = "function boot(k){if(loaded.has(k))return;";
    if (!data || !cCode || !html.includes(boot)) throw new Error("Invalid report bootstrap");
    // script 요소는 본문 파싱이 끝나기 전부터 존재하므로 마지막 태그 뒤의 완료 표시만 신뢰한다.
    const waitForC = 'if(k==="C"&&!window.twCReady){if(!window.twWaitingForC){window.twWaitingForC=true;window.addEventListener("tw-report-assets-ready",()=>{window.twWaitingForC=false;if(route()[0]==="C")render();},{once:true});}return;}';
    html = html.replace(dataTag, "").replace(cCodeTag, "").replace(boot, boot + waitForC);
    html = html.replace(/<script id="tgl-research-pdf-init"/, () =>
      data + cCode + '<script>window.twCReady=true;window.dispatchEvent(new Event("tw-report-assets-ready"));</script><script id="tgl-research-pdf-init"');
    return { html, pdf };
  };
  if (process.env.NODE_ENV === "development") return load();
  pending ??= load().catch((error) => { pending = undefined; throw error; });
  return pending;
}
