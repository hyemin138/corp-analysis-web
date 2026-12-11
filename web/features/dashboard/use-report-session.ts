'use client';
import { useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { sessionProbe } from '@/lib/auth/session-probe';

export function useReportSession(initialVersion: string) {
  const router = useRouter();
  useEffect(() => {
    let disposed = false;
    let forbiddenRefreshed = false;
    sessionProbe.seedVersion(initialVersion);
    let sdkChannel: BroadcastChannel | undefined;
    const credentials = () => document.cookie.split(';').map(x => x.trim()).filter(x => /^sb-[\w-]+-auth-token(?:\.\d+)?=/.test(x)).sort().join(';');
    let credentialSnapshot = credentials(); // Ephemeral browser-only equality check; never logged or used for authorization.
    const verify = (force = false) => {
      const current = credentials();
      if (current !== credentialSnapshot) { credentialSnapshot = current; sessionProbe.invalidate(); }
      void sessionProbe.check({ force, visible: !document.hidden }).then(result => {
        if (disposed) return;
        if (result.status === 401) window.location.replace('/auth/login');
        else if (result.status === 403) { if (!forbiddenRefreshed) { forbiddenRefreshed = true; router.refresh(); } }
        else if (result.changed) router.refresh();
      });
    };
    const focus = () => verify();
    const history = () => verify(true);
    const visibility = () => { if (!document.hidden) verify(); };
    const invalidate = () => { sessionProbe.invalidate(); };
    // A server action may still be writing replacement cookies. Invalidate now,
    // then verify on the next visible interaction instead of racing that action.
    const external = () => { sessionProbe.invalidate(); };
    const submit = (event: Event) => {
      if ((event.target as Element)?.matches('form[data-auth-action]')) {
        sessionProbe.invalidate();
        try { const c = new BroadcastChannel('tw-auth-state'); c.postMessage('changed'); c.close(); } catch {}
      }
    };
    let channel: BroadcastChannel | undefined;
    try { channel = new BroadcastChannel('tw-auth-state'); channel.onmessage = external; } catch {}
    window.addEventListener('focus', focus); window.addEventListener('popstate', history);
    document.addEventListener('visibilitychange', visibility); document.addEventListener('submit', submit, true);
    window.addEventListener('tw:session-change', invalidate);
    window.addEventListener('tw:supabase-auth', external);
    try {
      const source = process.env.NEXT_PUBLIC_SUPABASE_URL;
      if (source) {
        sdkChannel = new BroadcastChannel('sb-' + new URL(source).hostname.split('.')[0] + '-auth-token');
        sdkChannel.onmessage = external;
      }
    } catch { /* SDK cross-tab hints are optional; APIs still authenticate. */ }
    return () => {
      disposed = true; sdkChannel?.close(); channel?.close(); sessionProbe.invalidate();
      window.removeEventListener('tw:supabase-auth', external);
      window.removeEventListener('focus', focus); window.removeEventListener('popstate', history);
      document.removeEventListener('visibilitychange', visibility); document.removeEventListener('submit', submit, true);
      window.removeEventListener('tw:session-change', invalidate);
    };
  }, [router, initialVersion]);
}
