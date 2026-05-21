'use client';

import { TeachingMode, useSessionStore } from '@/features/session/store';

const modes: { value: TeachingMode; label: string }[] = [
  { value: 'teacher', label: 'Teacher' },
  { value: 'mentor', label: 'Mentor' },
  { value: 'friend', label: 'Friend' },
  { value: 'interviewer', label: 'Interviewer' },
  { value: 'beginner', label: 'Beginner' }
];

export default function ModeSelector() {
  const mode = useSessionStore((state) => state.mode);
  const setMode = useSessionStore((state) => state.setMode);

  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
      <h3 className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">
        Teaching Mode
      </h3>
      <div className="mt-4 grid grid-cols-2 gap-2">
        {modes.map((item) => (
          <button
            key={item.value}
            onClick={() => setMode(item.value)}
            className={`rounded-2xl px-3 py-2 text-sm transition ${
              mode === item.value
                ? 'bg-[var(--accent)] text-[var(--accent-ink)]'
                : 'border border-white/10 text-[var(--ink)] hover:border-[var(--accent)]'
            }`}
          >
            {item.label}
          </button>
        ))}
      </div>
    </section>
  );
}
