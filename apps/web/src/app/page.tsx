import AppShell from '@/components/shell/AppShell';
import TopBar from '@/components/layout/TopBar';
import BlackboardStage from '@/features/board/BlackboardStage';
import GenerateButton from '@/features/controls/GenerateButton';
import DepthSelector from '@/features/input/DepthSelector';
import ModeSelector from '@/features/input/ModeSelector';
import QuestionPanel from '@/features/input/QuestionPanel';
import PlaybackControls from '@/features/playback/PlaybackControls';
import ReplayControls from '@/features/session/ReplayControls';
import RuntimeDebugOverlay from '@/features/session/RuntimeDebugOverlay';
import SessionControls from '@/features/session/SessionControls';
import SessionOverview from '@/features/session/SessionOverview';
import SessionStatus from '@/features/session/SessionStatus';
import StreamingPanel from '@/features/session/StreamingPanel';
import ExportControls from '@/features/export/ExportControls';

export default function HomePage() {
  return (
    <main className="min-h-screen">
      <AppShell>
        <TopBar />
        <div className="mt-8 grid gap-6 lg:grid-cols-[320px_1fr_320px]">
          <div className="flex flex-col gap-4">
            <QuestionPanel />
            <ModeSelector />
            <DepthSelector />
            <div className="rounded-3xl border border-white/10 bg-[var(--panel)] p-5">
              <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">
                Quick Actions
              </p>
              <div className="mt-4 space-y-3">
                <GenerateButton />
                <PlaybackControls />
              </div>
            </div>
            <ReplayControls />
            <ExportControls />
          </div>

          <div className="flex flex-col gap-6">
            <BlackboardStage />
            <SessionOverview />
          </div>

          <div className="flex flex-col gap-4">
            <SessionStatus />
            <SessionControls />
            <StreamingPanel />
          </div>
        </div>
        <RuntimeDebugOverlay />
      </AppShell>
    </main>
  );
}
