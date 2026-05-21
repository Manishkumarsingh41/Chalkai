'use client';

import { useRef } from 'react';
import { exportPNG, exportPDF, downloadJSON } from '@/lib/export';
import { useSessionStore } from '@/features/session/store';
import { useNotificationStore } from '@/features/notifications/store';

export default function ExportControls() {
  const boardRef = useRef<HTMLDivElement>(null);
  const sessionId = useSessionStore((state) => state.sessionId);
  const runtime = useSessionStore((state) => state.runtime);
  const addToast = useNotificationStore((state) => state.addToast);

  const handleExportPNG = async () => {
    if (!boardRef.current) return;
    try {
      const filename = `chalkai-board-${Date.now()}.png`;
      await exportPNG(boardRef.current, filename);
      addToast('success', 'Board exported as PNG');
    } catch (error) {
      addToast('error', 'Failed to export PNG');
      console.error(error);
    }
  };

  const handleExportPDF = async () => {
    if (!boardRef.current) return;
    try {
      const filename = `chalkai-board-${Date.now()}.pdf`;
      await exportPDF(boardRef.current, filename);
      addToast('success', 'Board exported as PDF');
    } catch (error) {
      addToast('error', 'Failed to export PDF');
      console.error(error);
    }
  };

  const handleExportJSON = () => {
    try {
      const filename = `chalkai-session-${sessionId || 'snapshot'}-${Date.now()}.json`;
      downloadJSON(runtime, filename);
      addToast('success', 'Runtime state exported as JSON');
    } catch (error) {
      addToast('error', 'Failed to export JSON');
      console.error(error);
    }
  };

  return (
    <section className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
      <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">Export</p>
      <div className="mt-4 grid grid-cols-3 gap-2 text-xs">
        <button
          onClick={handleExportPNG}
          className="rounded-2xl border border-white/10 px-2 py-2 text-[var(--muted)] hover:bg-white/5"
        >
          PNG
        </button>
        <button
          onClick={handleExportPDF}
          className="rounded-2xl border border-white/10 px-2 py-2 text-[var(--muted)] hover:bg-white/5"
        >
          PDF
        </button>
        <button
          onClick={handleExportJSON}
          className="rounded-2xl border border-white/10 px-2 py-2 text-[var(--muted)] hover:bg-white/5"
        >
          JSON
        </button>
      </div>
      <div ref={boardRef} className="hidden" />
    </section>
  );
}
