'use client';

import { useSessionStore } from '@/features/session/store';

export default function BlackboardStage() {
  const runtime = useSessionStore((state) => state.runtime);

  return (
    <div className="relative flex h-full min-h-[420px] flex-col justify-between overflow-hidden rounded-[28px] border border-white/10 bg-[var(--board)] p-6 shadow-[0_30px_80px_rgba(0,0,0,0.45)]">
      <div className="absolute inset-0 opacity-30" style={{ backgroundImage: 'var(--board-grid)' }} />
      <div className="relative z-10">
        <p className="text-xs uppercase tracking-[0.3em] text-[var(--muted)]">Blackboard</p>
        <h2 className="mt-2 text-2xl font-semibold">Live Board</h2>
        <p className="mt-2 text-sm text-[var(--muted)]">
          {runtime.patches.length === 0
            ? 'Waiting for live patches...'
            : `${runtime.patches.length} patches received`}
        </p>
      </div>
      <div className="relative z-10 rounded-2xl border border-white/10 bg-black/30 p-4 text-xs text-[var(--muted)]">
        Runtime stays patch-driven. Rendering engine will consume these patches.
      </div>
    </div>
  );
}
