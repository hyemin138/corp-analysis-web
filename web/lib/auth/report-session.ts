import { createHash } from 'node:crypto';
import { authMode, getSession } from './session';
import { createClient } from '../supabase/server';

// Per-request result; no user/session cache on the server.
export async function checkReportSession(): Promise<{ status: number; headers: Record<string, string> }> {
  const mode = authMode();
  if (mode === 'demo') return { status: (await getSession()) ? 204 : 401, headers: {} };
  if (mode !== 'supabase') return { status: 503, headers: {} };
  let retryAfter: string | null = null;
  let transient = false;
  let rateLimited = false;
  try {
    const supabase = await createClient({ preserveCookies: () => transient, fetch: async (input, init) => {
      const response = await fetch(input, { ...init, signal: AbortSignal.any([AbortSignal.timeout(5000), ...(init?.signal ? [init.signal] : [])]) });
      transient = response.status === 429 || response.status >= 500;
      rateLimited = response.status === 429;
      if (response.status === 429) retryAfter = response.headers.get('retry-after');
      return response;
    } });
    const { data, error } = await supabase.auth.getUser();
    if ((!data.user || error) && transient) return { status: rateLimited ? 429 : 503, headers: rateLimited ? { 'Retry-After': retryAfter ?? '5' } : {} };
    if (error) return { status: error.status === 429 ? 429 : [400, 401].includes(error.status ?? 0) ? 401 : error.status === 403 ? 403 : 503,
      headers: error.status === 429 ? { 'Retry-After': retryAfter ?? '5' } : {} };
    if (!data.user) return { status: 401, headers: {} };
    if (data.user.banned_until && Date.parse(data.user.banned_until) > Date.now()) return { status: 403, headers: {} };
    const local = await supabase.auth.getSession(); // Expiry hint only; getUser above is the authorization check.
    return { status: 204, headers: {
      'X-Session-Version': createHash('sha256').update(JSON.stringify([data.user.id, data.user.app_metadata?.role, data.user.updated_at])).digest('hex'),
      ...(local.data.session?.expires_at ? { 'X-Session-Expires-At': String(local.data.session.expires_at) } : {}),
    } };
  } catch { return { status: 503, headers: {} }; }
}
