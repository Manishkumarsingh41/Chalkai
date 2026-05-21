import { boardStore } from "../state/boardStore";

export interface BoardSessionConfig {
  sessionId: string;
  document?: {
    id?: string;
  };
}

interface SessionDependencies {
  store: typeof boardStore;
}

export function createBoardSession(
  deps: SessionDependencies = {
    store: boardStore,
  }
) {
  return {
    start: (config: BoardSessionConfig) => {
      const state = deps.store.getState();

      state.setStatus("loading");

      state.setSession(
        config.sessionId,
        config.document?.id
      );
    },

    streaming: () => {
      deps.store.getState().setStatus("streaming");
    },

    pause: () => {
      deps.store.getState().setStatus("paused");
    },

    resume: () => {
      deps.store.getState().setStatus("streaming");
    },

    complete: () => {
      deps.store.getState().setStatus("completed");
    },

    cancel: () => {
      deps.store.getState().setStatus("cancelled");
    },

    error: () => {
      deps.store.getState().setStatus("error");
    },

    incrementPatch: () => {
      deps.store.getState().incrementPatchCount();
    },

    reset: () => {
      deps.store.getState().reset();
    },
  };
}