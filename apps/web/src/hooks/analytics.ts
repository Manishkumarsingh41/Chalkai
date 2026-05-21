'use client';

import { ReactNode, useEffect } from 'react';
import { validateEnv } from '@/lib/env';
import { useNotificationStore } from '@/features/notifications/store';

export function useAnalytics() {
  const addToast = useNotificationStore((state) => state.addToast);

  useEffect(() => {
    const trackEvent = (name: string, data?: unknown) => {
      if (process.env.NEXT_PUBLIC_ANALYTICS_ENDPOINT) {
        fetch(process.env.NEXT_PUBLIC_ANALYTICS_ENDPOINT, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ event: name, data, timestamp: Date.now() })
        }).catch(() => {});
      }
    };

    window.addEventListener('chalkai:event', (event) => {
      const customEvent = event as CustomEvent;
      trackEvent(customEvent.detail.name, customEvent.detail.data);
    });

    validateEnv();
  }, []);

  return {
    trackEvent: (name: string, data?: unknown) => {
      const event = new CustomEvent('chalkai:event', { detail: { name, data } });
      window.dispatchEvent(event);
    }
  };
}

export function trackEvent(name: string, data?: unknown): void {
  const event = new CustomEvent('chalkai:event', { detail: { name, data } });
  window.dispatchEvent(event);
}
