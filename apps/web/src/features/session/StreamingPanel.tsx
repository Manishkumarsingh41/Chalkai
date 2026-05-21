'use client';

import { motion } from 'framer-motion';
import { useSessionStore } from '@/features/session/store';

export default function StreamingPanel() {
  const runtime = useSessionStore((state) => state.runtime);
  const error = useSessionStore((state) => state.error);

  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
      <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">Live Lesson</p>
      <motion.div
        initial={{ opacity: 0, y: 8 }}
        animate={{ opacity: 1, y: 0 }}
        className="mt-4 space-y-3"
      >
        <div className="rounded-2xl border border-white/10 px-4 py-3">
          <p className="text-xs text-[var(--muted)]">Steps</p>
          <p className="text-lg font-semibold">{runtime.steps.length}</p>
        </div>
        <div className="rounded-2xl border border-white/10 px-4 py-3">
          <p className="text-xs text-[var(--muted)]">Timeline Events</p>
          <p className="text-lg font-semibold">{runtime.timeline.length}</p>
        </div>
        <div className="rounded-2xl border border-white/10 px-4 py-3">
          <p className="text-xs text-[var(--muted)]">Patches</p>
          <p className="text-lg font-semibold">{runtime.patches.length}</p>
        </div>
        {error ? (
          <div className="rounded-2xl border border-rose-500/40 bg-rose-500/10 px-4 py-3 text-sm text-rose-100">
            {error}
          </div>
        ) : null}
      </motion.div>
    </section>
  );
}
