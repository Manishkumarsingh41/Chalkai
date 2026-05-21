'use client';

import LoadingSkeleton from '@/features/controls/LoadingSkeleton';
import { useSessionStore } from '@/features/session/store';

export default function SessionOverview() {
  const runtime = useSessionStore((state) => state.runtime);
  const isBusy = useSessionStore((state) => state.isBusy);

  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
      <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">Runtime Overview</p>
      <div className="mt-4">
        {isBusy ? (
          <LoadingSkeleton />
        ) : (
          <div className="grid grid-cols-2 gap-3 text-sm">
            <div className="rounded-2xl border border-white/10 px-3 py-2">
              Steps: {runtime.steps.length}
            </div>
            <div className="rounded-2xl border border-white/10 px-3 py-2">
              Timeline: {runtime.timeline.length}
            </div>
            <div className="rounded-2xl border border-white/10 px-3 py-2">
              Patches: {runtime.patches.length}
            </div>
            <div className="rounded-2xl border border-white/10 px-3 py-2">
              Last seq: {runtime.lastSeq}
            </div>
          </div>
        )}
      </div>
    </section>
  );
}
