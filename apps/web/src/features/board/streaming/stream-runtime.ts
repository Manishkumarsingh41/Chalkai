import type { SessionEvent } from './session-client';

export type RuntimeState = {
  lastSeq: number;
  patches: Record<string, unknown>[];
  timeline: Record<string, unknown>[];
  steps: Record<string, unknown>[];
  status: 'idle' | 'running' | 'paused' | 'completed' | 'cancelled';
};

export class StreamRuntime {
  private state: RuntimeState = {
    lastSeq: 0,
    patches: [],
    timeline: [],
    steps: [],
    status: 'idle'
  };

  getSnapshot(): RuntimeState {
    return { ...this.state };
  }

  applyEvent(event: SessionEvent): RuntimeState {
    if (event.seq <= this.state.lastSeq) {
      return this.state;
    }

    this.state.lastSeq = event.seq;

    if (event.type === 'stream') {
      const data = event.data as Record<string, unknown>;
      if (data.patches && Array.isArray(data.patches)) {
        this.state.patches = [...this.state.patches, ...(data.patches as Record<string, unknown>[])];
      }
    }

    if (event.type === 'plan') {
      const data = event.data as Record<string, unknown>;
      if (data.steps && Array.isArray(data.steps)) {
        this.state.steps = data.steps as Record<string, unknown>[];
      }
      if (data.timeline && Array.isArray(data.timeline)) {
        this.state.timeline = data.timeline as Record<string, unknown>[];
      }
    }

    if (event.type === 'session' || event.type === 'done') {
      const data = event.data as Record<string, unknown>;
      const status = data.status as RuntimeState['status'] | undefined;
      if (status) {
        this.state.status = status;
      }
    }

    if (event.type === 'error') {
      this.state.status = 'cancelled';
    }

    return this.state;
  }
}
