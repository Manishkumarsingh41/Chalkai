'use client';

import { useSessionStore } from '@/features/session/store';

export default function PlaybackControls() {
  const pause = useSessionStore((state) => state.pauseSession);
  const resume = useSessionStore((state) => state.resumeSession);
  const cancel = useSessionStore((state) => state.cancelSession);

  return (
    <section className="grid grid-cols-3 gap-2">
      <button
        onClick={() => pause()}
        className="rounded-2xl border border-white/10 px-3 py-2 text-xs uppercase tracking-[0.2em] text-[var(--muted)]"
      >
        Pause
      </button>
      <button
        onClick={() => resume()}
        className="rounded-2xl border border-white/10 px-3 py-2 text-xs uppercase tracking-[0.2em] text-[var(--muted)]"
      >
        Resume
      </button>
      <button
        onClick={() => cancel()}
        className="rounded-2xl border border-rose-500/40 px-3 py-2 text-xs uppercase tracking-[0.2em] text-rose-200"
      >
        Cancel
      </button>
    </section>
  );
}
