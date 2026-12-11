import { createHash } from 'node:crypto';
import { authMode, getSession } from './session';
import { createClient } from '../supabase/server';
import { authFailureStatus } from './failure-status.mjs';

// Per-request result; no user/session cache on the server.
export async function checkReportSession(): Promise<{ status: number; headers: Record<string, string> }> {
  const mode = authMode();
  if (mode === 'demo') return { status: (await getSession()) ? 204 : 401, headers: {} };
  if (mode !== 'supabase') return { status: 503, headers: {} };
  let retryAfter: string | null = null;
  let transient = false;
  let rateLimited = false;
  const deadline = AbortSignal.timeout(5000);
  const stopRetry = () => new Response(JSON.stringify({code:'temporary_upstream_failure',message:'Temporary authentication provider failure'}), {status:400,headers:{'Content-Type':'application/json'}});
  try {
    const supabase = await createClient({ preserveCookies: () => transient, fetch: async (input, init) => {
      if (transient) return stopRetry();
      let response: Response;
      try { response = await fetch(input, { ...init, signal: AbortSignal.any([deadline, ...(init?.signal ? [init.signal] : [])]) }); }
      catch { transient = true; return stopRetry(); }
      transient = response.status === 429 || response.status >= 500;
      rateLimited = response.status === 429;
      if (response.status === 429) retryAfter = response.headers.get('retry-after');
      // Stop the SDK's internal refresh retry loop for this request. This sentinel
      // never crosses our HTTP boundary: the original 429/503 is returned below,
      // and preserveCookies prevents an SDK refresh failure clearing the session.
      if (transient) { await response.body?.cancel().catch(() => {}); return stopRetry(); }
      return response;
    } });
    const { data, error } = await supabase.auth.getUser();
    if ((!data.user || error) && transient) return { status: rateLimited ? 429 : 503, headers: rateLimited ? { 'Retry-After': retryAfter ?? '5' } : {} };
    if (error) return { status: authFailureStatus(error),
      headers: error.status === 429 ? { 'Retry-After': retryAfter ?? '5' } : {} };
    if (!data.user) return { status: 401, headers: {} };
    if (data.user.banned_until && Date.parse(data.user.banned_until) > Date.now()) return { status: 403, headers: {} };
    const local = await supabase.auth.getSession(); // Expiry hint only; getUser above is the authorization check.
    return { status: 204, headers: {
      'X-Session-Version': createHash('sha256').update((data.user.email ?? '')+'\0'+(data.user.app_metadata?.role === 'admin' ? 'admin' : 'user')).digest('hex'),
      ...(local.data.session?.expires_at ? { 'X-Session-Expires-At': String(local.data.session.expires_at) } : {}),
    } };
  } catch { return { status: 503, headers: {} }; }
}
