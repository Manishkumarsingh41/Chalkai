'use client';

import { useEffect } from 'react';
import { useSessionStore } from '@/features/session/store';

export default function ThemeBridge() {
  const theme = useSessionStore((state) => state.theme);

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  return null;
}
