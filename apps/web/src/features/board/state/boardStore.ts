import { create } from "zustand";

type SessionStatus =
  | "idle"
  | "loading"
  | "streaming"
  | "paused"
  | "completed"
  | "cancelled"
  | "error";

interface BoardState {
  sessionId?: string;
  documentId?: string;

  status: SessionStatus;

  patchCount: number;

  setStatus: (status: SessionStatus) => void;

  setSession: (
    sessionId?: string,
    documentId?: string
  ) => void;

  incrementPatchCount: () => void;

  reset: () => void;
}

export const useBoardStore = create<BoardState>((set) => ({
  sessionId: undefined,
  documentId: undefined,

  status: "idle",

  patchCount: 0,

  setStatus: (status) =>
    set({
      status,
    }),

  setSession: (sessionId, documentId) =>
    set({
      sessionId,
      documentId,
    }),

  incrementPatchCount: () =>
    set((state) => ({
      patchCount: state.patchCount + 1,
    })),

  reset: () =>
    set({
      sessionId: undefined,
      documentId: undefined,
      status: "idle",
      patchCount: 0,
    }),
}));

export const boardStore = useBoardStore;