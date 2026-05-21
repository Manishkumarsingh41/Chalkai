'use client';

import { ExplanationDepth, useSessionStore } from '@/features/session/store';

const depths: { value: ExplanationDepth; label: string }[] = [
  { value: 'simple', label: 'Simple' },
  { value: 'brief', label: 'Brief' },
  { value: 'standard', label: 'Standard' },
  { value: 'long', label: 'Long' },
  { value: 'deep', label: 'Deep' }
];

export default function DepthSelector() {
  const depth = useSessionStore((state) => state.depth);
  const setDepth = useSessionStore((state) => state.setDepth);

  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
      <h3 className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">
        Explanation Depth
      </h3>
      <div className="mt-4 grid grid-cols-2 gap-2">
        {depths.map((item) => (
          <button
            key={item.value}
            onClick={() => setDepth(item.value)}
            className={`rounded-2xl px-3 py-2 text-sm transition ${
              depth === item.value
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
