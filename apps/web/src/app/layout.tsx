import type { Metadata } from 'next';
import './globals.css';
import ThemeBridge from '@/components/shell/ThemeBridge';
import EnvValidator from '@/features/performance/EnvValidator';
import ErrorBoundary from '@/features/performance/ErrorBoundary';
import ToastContainer from '@/features/notifications/ToastContainer';

export const metadata: Metadata = {
  title: 'ChalkAI',
  description: 'AI-powered visual blackboard platform'
};

export default function RootLayout({
  children
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-[var(--surface)] text-[var(--ink)] antialiased">
        <ErrorBoundary>
          <ThemeBridge />
          <EnvValidator />
          {children}
          <ToastContainer />
        </ErrorBoundary>
      </body>
    </html>
  );
}
