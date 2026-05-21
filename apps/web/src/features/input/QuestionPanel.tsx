'use client';

import { useSessionStore } from '@/features/session/store';

export default function QuestionPanel() {
  const question = useSessionStore((state) => state.question);
  const setQuestion = useSessionStore((state) => state.setQuestion);

  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5 shadow-[0_20px_60px_rgba(0,0,0,0.35)]">
      <h2 className="text-sm font-semibold uppercase tracking-[0.2em] text-[var(--muted)]">
        Question
      </h2>
      <textarea
        value={question}
        onChange={(event) => setQuestion(event.target.value)}
        rows={5}
        placeholder="Ask ChalkAI to teach a concept..."
        className="mt-4 w-full rounded-2xl border border-white/10 bg-transparent p-4 text-base text-[var(--ink)] outline-none transition focus:border-[var(--accent)]"
      />
      <div className="mt-4 grid grid-cols-2 gap-3 text-xs text-[var(--muted)]">
        <div className="rounded-2xl border border-dashed border-white/15 px-4 py-3">
          Image input (soon)
        </div>
        <div className="rounded-2xl border border-dashed border-white/15 px-4 py-3">
          URL input (soon)
        </div>
      </div>
    </section>
  );
}
