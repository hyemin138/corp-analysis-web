// Browser UX hint only. Every protected API still verifies its own session.
export type ProbeResult = { status: number; cached?: boolean; retryAt?: number; version?: string; changed?: boolean };
export function createSessionProbe(fetcher: typeof fetch = fetch, now = Date.now) {
  let pending: Promise<ProbeResult> | undefined;
  let controller: AbortController | undefined;
  let generation = 0, lastSuccess = -Infinity, retryAt = 0, failures = 0, expiresAt = Infinity;
  let version: string | undefined;
  function invalidate() {
    generation++; controller?.abort(); pending = undefined; controller = undefined;
    // Keep only an opaque comparison marker so the next server-verified role change refreshes the shell.
    lastSuccess = -Infinity; retryAt = 0; failures = 0; expiresAt = Infinity;
  }
  function check({ force = false, visible = true } = {}): Promise<ProbeResult> {
    if (!visible) return Promise.resolve({ status: 0 });
    if (pending) return pending;
    if (now() < retryAt) return Promise.resolve({ status: 0, retryAt });
    if (!force && now() - lastSuccess < 30000 && now() + 5000 < expiresAt) return Promise.resolve({ status: 204, cached: true });
    const epoch = generation;
    const abort = new AbortController(); controller = abort;
    const timer = setTimeout(() => abort.abort(), 5000);
    pending = (async (): Promise<ProbeResult> => {
      try {
        const response = await fetcher('/api/auth/session', { cache: 'no-store', credentials: 'same-origin', signal: abort.signal });
        if (epoch !== generation) return { status: 0 };
        if (response.status === 204) {
          const nextVersion = response.headers.get('x-session-version') ?? undefined;
          const changed = !!version && version !== nextVersion;
          version = nextVersion; lastSuccess = now(); failures = 0; retryAt = 0;
          const expiry = Number(response.headers.get('x-session-expires-at'));
          expiresAt = expiry > 0 ? expiry * 1000 : Infinity;
          return { status: 204, version, changed };
        }
        lastSuccess = -Infinity;
        if (response.status === 401 || response.status === 403) {
          version = undefined; retryAt = Infinity;
          return { status: response.status };
        }
        const retry = response.headers.get('retry-after');
        const seconds = retry && /^\d+(\.\d+)?$/.test(retry) ? Number(retry) * 1000 : NaN;
        const until = retry ? Date.parse(retry) : NaN;
        const delay = Number.isFinite(seconds) ? seconds : Number.isFinite(until) ? Math.max(0, until - now()) : Math.min(60000, 2000 * 2 ** Math.min(failures++, 5));
        retryAt = now() + Math.max(1000, delay);
        return { status: response.status, retryAt };
      } catch {
        if (epoch !== generation) return { status: 0 };
        lastSuccess = -Infinity;
        retryAt = now() + Math.min(60000, 2000 * 2 ** Math.min(failures++, 5));
        return { status: 503, retryAt };
      } finally {
        clearTimeout(timer);
        if (epoch === generation) { pending = undefined; controller = undefined; }
      }
    })();
    return pending;
  }
  return { check, invalidate, seedVersion: (value: string) => { version = value; } };
}
export const sessionProbe = createSessionProbe();
export function notifySessionChange() {
  sessionProbe.invalidate();
  if (typeof window === 'undefined') return;
  window.dispatchEvent(new Event('tw:session-change'));
  try { const channel = new BroadcastChannel('tw-auth-state'); channel.postMessage('changed'); channel.close(); } catch { /* Storage/broadcast may be unavailable. */ }
}
