'use client';

export default function LoadingSkeleton() {
  return (
    <div className="space-y-3">
      <div className="h-4 w-3/4 animate-pulse rounded-full bg-white/10" />
      <div className="h-4 w-full animate-pulse rounded-full bg-white/10" />
      <div className="h-4 w-1/2 animate-pulse rounded-full bg-white/10" />
    </div>
  );
}
