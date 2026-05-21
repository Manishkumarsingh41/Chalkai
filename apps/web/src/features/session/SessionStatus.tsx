'use client';

import { useSessionStore } from '@/features/session/store';

export default function SessionStatus() {
  const status = useSessionStore((state) => state.status);
  const sessionId = useSessionStore((state) => state.sessionId);

  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
      <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">Session</p>
      <div className="mt-3 flex items-center justify-between">
        <div>
          <p className="text-lg font-semibold capitalize">{status}</p>
          <p className="text-xs text-[var(--muted)]">
            {sessionId ? `ID ${sessionId.slice(0, 8)}...` : 'No active session'}
          </p>
        </div>
        <div className="h-3 w-3 rounded-full bg-[var(--accent)] shadow-[0_0_20px_rgba(125,211,252,0.7)]" />
      </div>
    </section>
  );
}
