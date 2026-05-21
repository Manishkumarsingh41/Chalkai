'use client';

import { useSessionStore, ThemeName } from '@/features/session/store';

const themes: { value: ThemeName; label: string }[] = [
  { value: 'blackboard', label: 'Blackboard' },
  { value: 'whiteboard', label: 'Whiteboard' },
  { value: 'notebook', label: 'Notebook' }
];

export default function ThemeSwitcher() {
  const theme = useSessionStore((state) => state.theme);
  const setTheme = useSessionStore((state) => state.setTheme);

  return (
    <div className="flex items-center gap-2 rounded-full border border-white/10 bg-[var(--panel)] px-2 py-1">
      {themes.map((item) => (
        <button
          key={item.value}
          onClick={() => setTheme(item.value)}
          className={`rounded-full px-3 py-1 text-xs transition ${
            theme === item.value
              ? 'bg-[var(--accent)] text-[var(--accent-ink)]'
              : 'text-[var(--muted)]'
          }`}
        >
          {item.label}
        </button>
      ))}
    </div>
  );
}
