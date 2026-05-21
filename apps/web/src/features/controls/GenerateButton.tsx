'use client';

import { useSessionStore } from '@/features/session/store';

export default function GenerateButton() {
  const startSession = useSessionStore((state) => state.startSession);
  const isBusy = useSessionStore((state) => state.isBusy);
  const question = useSessionStore((state) => state.question);

  return (
    <button
      onClick={() => startSession()}
      disabled={isBusy || question.trim().length === 0}
      className="w-full rounded-2xl bg-[var(--accent)] px-4 py-3 text-sm font-semibold text-[var(--accent-ink)] shadow-[0_20px_50px_rgba(15,23,42,0.35)] transition disabled:cursor-not-allowed disabled:opacity-60"
    >
      {isBusy ? 'Generating session...' : 'Generate Session'}
    </button>
  );
}
