import { getSession } from "@/lib/auth/session";
import { readReportAssets } from "@/lib/dashboard-report";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  if (!(await getSession())) return new Response("Unauthorized", {
    status: 401, headers: { "Cache-Control": "no-store" },
  });
  const { pdf } = await readReportAssets();
  return new Response(new Uint8Array(pdf), { headers: {
    "Content-Type": "application/pdf",
    "Cache-Control": "private, no-store",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "SAMEORIGIN",
    "Content-Security-Policy": "frame-ancestors 'self'",
    "Referrer-Policy": "same-origin",
  } });
}
