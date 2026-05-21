'use client';

export function EmptyState() {
  return (
    <div className="rounded-3xl border border-white/10 bg-[var(--panel)] p-12 text-center">
      <p className="text-lg font-semibold">No lesson yet</p>
      <p className="mt-2 text-sm text-[var(--muted)]">
        Ask a question to generate an interactive lesson
      </p>
    </div>
  );
}

export function LoadingState() {
  return (
    <div className="rounded-3xl border border-white/10 bg-[var(--panel)] p-12">
      <div className="space-y-3">
        <div className="h-4 animate-pulse rounded-full bg-white/10" />
        <div className="h-4 w-3/4 animate-pulse rounded-full bg-white/10" />
        <div className="h-4 w-1/2 animate-pulse rounded-full bg-white/10" />
      </div>
    </div>
  );
}

export function ErrorState({ error }: { error: string }) {
  return (
    <div className="rounded-3xl border border-rose-500/40 bg-rose-500/10 p-8">
      <p className="font-semibold text-rose-100">Error occurred</p>
      <p className="mt-2 text-sm text-rose-200">{error}</p>
    </div>
  );
}
