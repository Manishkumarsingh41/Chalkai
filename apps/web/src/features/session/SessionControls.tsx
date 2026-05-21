'use client';

import PlaybackControls from '@/features/playback/PlaybackControls';

export default function SessionControls() {
  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
      <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">Session Controls</p>
      <div className="mt-4 space-y-4">
        <PlaybackControls />
      </div>
    </section>
  );
}
