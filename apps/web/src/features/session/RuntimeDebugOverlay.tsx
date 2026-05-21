'use client';

import { useMemo } from 'react';
import { useSessionStore } from '@/features/session/store';

export default function RuntimeDebugOverlay() {
  const runtime = useSessionStore((state) => state.runtime);
  const status = useSessionStore((state) => state.status);
  const sessionId = useSessionStore((state) => state.sessionId);

  const payload = useMemo(
    () => ({
      sessionId,
      status,
      lastSeq: runtime.lastSeq,
      patches: runtime.patches.length,
      steps: runtime.steps.length,
      timeline: runtime.timeline.length
    }),
    [runtime, status, sessionId]
  );

  if (process.env.NODE_ENV !== 'development') {
    return null;
  }

  return (
    <div className="fixed bottom-6 right-6 z-50 rounded-2xl border border-white/10 bg-black/70 px-4 py-3 text-xs text-white shadow-[0_20px_50px_rgba(0,0,0,0.5)]">
      <pre>{JSON.stringify(payload, null, 2)}</pre>
    </div>
  );
}
