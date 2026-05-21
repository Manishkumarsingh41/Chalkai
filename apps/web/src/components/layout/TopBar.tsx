import ThemeSwitcher from '@/features/themes/ThemeSwitcher';

export default function TopBar() {
  return (
    <div className="flex items-center justify-between">
      <div className="flex items-center gap-3">
        <div className="h-10 w-10 rounded-2xl border border-white/10 bg-white/5 shadow-[0_10px_30px_rgba(0,0,0,0.35)]" />
        <div>
          <p className="text-xs uppercase tracking-[0.2em] text-[var(--muted)]">
            ChalkAI
          </p>
          <h1 className="text-xl font-semibold tracking-tight">Live Teaching Studio</h1>
        </div>
      </div>
      <ThemeSwitcher />
    </div>
  );
}
