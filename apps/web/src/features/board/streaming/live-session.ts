import type { LessonRequest, SessionEvent, SessionHandle } from './session-client';
import { SessionClient } from './session-client';
import { StreamRuntime, type RuntimeState } from './stream-runtime';

export type LiveSession = {
  state: RuntimeState;
  start: (request: LessonRequest) => Promise<void>;
  pause: () => Promise<void>;
  resume: () => Promise<void>;
  cancel: () => Promise<void>;
  replay: (since: number) => Promise<void>;
};

export class LiveSessionRuntime implements LiveSession {
  private runtime = new StreamRuntime();
  private handle: SessionHandle | null = null;
  private stateSnapshot: RuntimeState = this.runtime.getSnapshot();

  constructor(
    private readonly client: SessionClient,
    private readonly onUpdate?: (state: RuntimeState) => void,
    private readonly onError?: (error: Error) => void
  ) {}

  get state(): RuntimeState {
    return this.stateSnapshot;
  }

  get sessionId(): string | null {
    return this.handle?.sessionId ?? null;
  }

  private notify() {
    this.onUpdate?.(this.stateSnapshot);
  }

  async start(request: LessonRequest): Promise<void> {
    this.handle = await this.client.startSession(
      request,
      (event: SessionEvent) => {
        if (event.type === 'error') {
          const data = event.data as { errors?: string[] };
          const message = data.errors?.[0] ?? 'Streaming error';
          this.onError?.(new Error(message));
        }
        this.stateSnapshot = this.runtime.applyEvent(event);
        this.notify();
      },
      (error) => {
        if (this.handle) {
          this.handle.reconnect(this.stateSnapshot.lastSeq);
          return;
        }
        this.stateSnapshot = { ...this.stateSnapshot, status: 'cancelled' };
        this.notify();
        this.onError?.(error);
      }
    );
  }

  async pause(): Promise<void> {
    if (!this.handle) {
      return;
    }
    await this.handle.pause();
  }

  async resume(): Promise<void> {
    if (!this.handle) {
      return;
    }
    await this.handle.resume();
  }

  async cancel(): Promise<void> {
    if (!this.handle) {
      return;
    }
    await this.handle.cancel();
    this.handle.close();
    this.notify();
  }

  async replay(since: number): Promise<void> {
    if (!this.handle) {
      return;
    }
    const events = await this.handle.replay(since);
    events.forEach((event) => {
      this.stateSnapshot = this.runtime.applyEvent(event);
    });
    this.notify();
  }
}
