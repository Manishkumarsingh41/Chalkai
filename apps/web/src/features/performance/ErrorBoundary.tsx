'use client';

import { ReactNode } from 'react';
import { useEffect, useState } from 'react';

interface ErrorBoundaryProps {
  children: ReactNode;
  fallback?: (error: Error) => ReactNode;
}

export default function ErrorBoundary({ children, fallback }: ErrorBoundaryProps) {
  const [error, setError] = useState<Error | null>(null);

  useEffect(() => {
    const handleError = (event: ErrorEvent) => {
      setError(event.error);
    };
    window.addEventListener('error', handleError);
    return () => window.removeEventListener('error', handleError);
  }, []);

  if (error) {
    return (
      <div className="mx-auto flex min-h-screen max-w-4xl flex-col items-center justify-center px-6 py-10">
        <div className="rounded-3xl border border-rose-500/40 bg-rose-500/10 p-8">
          <h2 className="text-lg font-semibold text-rose-100">Something went wrong</h2>
          <p className="mt-2 text-sm text-rose-200">{error.message}</p>
          {fallback ? (
            fallback(error)
          ) : (
            <button
              onClick={() => window.location.reload()}
              className="mt-4 rounded-xl bg-rose-500/30 px-4 py-2 text-sm text-rose-100 hover:bg-rose-500/40"
            >
              Reload page
            </button>
          )}
        </div>
      </div>
    );
  }

  return children;
}
