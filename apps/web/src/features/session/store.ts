'use client';

import { create } from 'zustand';
import { LiveSessionRuntime } from '@/features/board/streaming/live-session';
import { SessionClient } from '@/features/board/streaming/session-client';
import type { RuntimeState } from '@/features/board/streaming/stream-runtime';
import { saveDraft, saveSessionSnapshot, getLatestSession, type SessionDraft } from '@/lib/persistence';

export type TeachingMode = 'teacher' | 'friend' | 'mentor' | 'interviewer' | 'beginner';
export type ExplanationDepth = 'simple' | 'brief' | 'standard' | 'long' | 'deep';
export type ThemeName = 'blackboard' | 'whiteboard' | 'notebook';

const defaultRuntime: RuntimeState = {
  lastSeq: 0,
  patches: [],
  timeline: [],
  steps: [],
  status: 'idle'
};

type SessionStore = {
  question: string;
  mode: TeachingMode;
  depth: ExplanationDepth;
  theme: ThemeName;
  status: RuntimeState['status'];
  sessionId: string | null;
  runtime: RuntimeState;
  lastSeq: number;
  isBusy: boolean;
  error: string | null;
  setQuestion: (value: string) => void;
  setMode: (value: TeachingMode) => void;
  setDepth: (value: ExplanationDepth) => void;
  setTheme: (value: ThemeName) => void;
  startSession: () => Promise<void>;
  pauseSession: () => Promise<void>;
  resumeSession: () => Promise<void>;
  cancelSession: () => Promise<void>;
  replaySession: (since: number) => Promise<void>;
  restoreFromDraft: (draft: SessionDraft) => void;
  restoreLastSession: () => void;
  autosaveDraft: () => void;
};

const apiBase = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';
const client = new SessionClient(apiBase);
let runtime: LiveSessionRuntime | null = null;
let autosaveInterval: NodeJS.Timeout | null = null;

export const useSessionStore = create<SessionStore>((set, get) => ({
  question: '',
  mode: 'teacher',
  depth: 'standard',
  theme: 'blackboard',
  status: 'idle',
  sessionId: null,
  runtime: defaultRuntime,
  lastSeq: 0,
  isBusy: false,
  error: null,
  setQuestion: (value) => set({ question: value }),
  setMode: (value) => set({ mode: value }),
  setDepth: (value) => set({ depth: value }),
  setTheme: (value) => set({ theme: value }),
  autosaveDraft: () => {
    const { question, mode, depth } = get();
    if (question.trim()) {
      const draft: SessionDraft = {
        id: `draft-${Date.now()}`,
        question,
        mode,
        depth,
        createdAt: Date.now(),
        updatedAt: Date.now()
      };
      saveDraft(draft);
    }
  },
  restoreFromDraft: (draft: SessionDraft) => {
    set({
      question: draft.question,
      mode: draft.mode as TeachingMode,
      depth: draft.depth as ExplanationDepth
    });
  },
  restoreLastSession: () => {
    const lastSession = getLatestSession();
    if (lastSession) {
      set({
        sessionId: lastSession.sessionId,
        runtime: lastSession.runtimeState as RuntimeState,
        status: lastSession.status as any,
        lastSeq: lastSession.lastSeq
      });
    }
  },
  startSession: async () => {
    const { question, mode, depth } = get();
    if (!question.trim()) {
      return;
    }

    set({ isBusy: true, error: null });

    // Setup autosave
    if (autosaveInterval) clearInterval(autosaveInterval);
    autosaveInterval = setInterval(() => {
      get().autosaveDraft();
    }, 30000); // Every 30 seconds

    if (!runtime) {
      runtime = new LiveSessionRuntime(
        client,
        (nextState) => {
          set({
            runtime: nextState,
            status: nextState.status,
            lastSeq: nextState.lastSeq
          });
          // Save snapshot on each update
          const { sessionId } = get();
          if (sessionId && nextState.status !== 'idle') {
            saveSessionSnapshot({
              sessionId,
              status: nextState.status,
              lastSeq: nextState.lastSeq,
              runtimeState: nextState,
              timestamp: Date.now()
            });
          }
        },
        (error) => set({ error: error.message })
      );
    }

    try {
      await runtime.start({
        userQuestion: question,
        topic: question,
        mode,
        depth
      });
      set({
        sessionId: runtime.sessionId,
        status: runtime.state.status
      });
    } catch (error) {
      set({ error: (error as Error).message });
    } finally {
      set({ isBusy: false });
    }
  },
  pauseSession: async () => {
    if (!runtime) {
      return;
    }
    await runtime.pause();
    set({ status: runtime.state.status });
  },
  resumeSession: async () => {
    if (!runtime) {
      return;
    }
    await runtime.resume();
    set({ status: runtime.state.status });
  },
  cancelSession: async () => {
    if (!runtime) {
      return;
    }
    if (autosaveInterval) clearInterval(autosaveInterval);
    await runtime.cancel();
    set({ status: runtime.state.status });
  },
  replaySession: async (since) => {
    if (!runtime) {
      return;
    }
    await runtime.replay(since);
    set({ runtime: runtime.state, lastSeq: runtime.state.lastSeq });
  }
}));
