'use client';

import { motion, AnimatePresence } from 'framer-motion';
import { useNotificationStore } from './store';

export default function ToastContainer() {
  const toasts = useNotificationStore((state) => state.toasts);
  const removeToast = useNotificationStore((state) => state.removeToast);

  const bgColors = {
    info: 'bg-blue-500/20 border-blue-500/40 text-blue-100',
    success: 'bg-emerald-500/20 border-emerald-500/40 text-emerald-100',
    warning: 'bg-amber-500/20 border-amber-500/40 text-amber-100',
    error: 'bg-rose-500/20 border-rose-500/40 text-rose-100'
  };

  return (
    <div className="fixed bottom-6 right-6 z-50 flex flex-col gap-2">
      <AnimatePresence>
        {toasts.map((toast) => (
          <motion.div
            key={toast.id}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 8 }}
            className={`rounded-2xl border px-4 py-3 text-sm ${bgColors[toast.type]}`}
          >
            <div className="flex items-center justify-between gap-4">
              <p>{toast.message}</p>
              <button
                onClick={() => removeToast(toast.id)}
                className="text-lg opacity-60 hover:opacity-100"
              >
                ×
              </button>
            </div>
          </motion.div>
        ))}
      </AnimatePresence>
    </div>
  );
}
