'use client';

import { useState } from 'react';
import { useSessionStore } from '@/features/session/store';

export default function ReplayControls() {
  const replay = useSessionStore((state) => state.replaySession);
  const lastSeq = useSessionStore((state) => state.lastSeq);
  const [since, setSince] = useState(0);

  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
      <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">Replay</p>
      <div className="mt-3 flex items-center gap-2">
        <input
          type="number"
          value={since}
          min={0}
          onChange={(event) => setSince(Number(event.target.value))}
          className="w-20 rounded-xl border border-white/10 bg-transparent px-3 py-2 text-sm"
        />
        <button
          onClick={() => replay(since)}
          className="rounded-2xl border border-white/10 px-4 py-2 text-xs uppercase tracking-[0.2em] text-[var(--muted)]"
        >
          Replay
        </button>
        <span className="text-xs text-[var(--muted)]">Last seq {lastSeq}</span>
      </div>
    </section>
  );
}
