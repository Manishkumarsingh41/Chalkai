export type LessonRequest = {
  userQuestion: string;
  topic: string;
  mode: 'teacher' | 'friend' | 'mentor' | 'interviewer' | 'beginner';
  depth: 'simple' | 'brief' | 'standard' | 'long' | 'deep';
  priorKnowledge?: string;
};

export type SessionEvent = {
  seq: number;
  type: string;
  timestamp: number;
  data: Record<string, unknown>;
};

export type SessionHandle = {
  sessionId: string;
  close: () => void;
  pause: () => Promise<void>;
  resume: () => Promise<void>;
  cancel: () => Promise<void>;
  replay: (since: number) => Promise<SessionEvent[]>;
  reconnect: (since: number) => void;
};

export class SessionClient {
  constructor(private readonly baseUrl: string) {}

  async startSession(
    request: LessonRequest,
    onEvent: (event: SessionEvent) => void,
    onError: (error: Error) => void,
    since = 0
  ): Promise<SessionHandle> {
    const response = await fetch(`${this.baseUrl}/sessions/start`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_question: request.userQuestion,
        topic: request.topic,
        mode: request.mode,
        depth: request.depth,
        prior_knowledge: request.priorKnowledge ?? null
      })
    });

    if (!response.ok) {
      throw new Error('Failed to start session');
    }

    const payload = (await response.json()) as { session_id: string };
    let source = this.openStream(payload.session_id, since, onEvent, onError);

    const reconnect = (nextSince: number) => {
      source.close();
      source = this.openStream(payload.session_id, nextSince, onEvent, onError);
    };

    return {
      sessionId: payload.session_id,
      close: () => source.close(),
      pause: async () => {
        await fetch(`${this.baseUrl}/sessions/${payload.session_id}/pause`, { method: 'POST' });
      },
      resume: async () => {
        await fetch(`${this.baseUrl}/sessions/${payload.session_id}/resume`, { method: 'POST' });
      },
      cancel: async () => {
        await fetch(`${this.baseUrl}/sessions/${payload.session_id}/cancel`, { method: 'POST' });
      },
      replay: async (replaySince: number) => {
        const replayResponse = await fetch(
          `${this.baseUrl}/sessions/${payload.session_id}/replay?since=${replaySince}`
        );
        if (!replayResponse.ok) {
          throw new Error('Replay failed');
        }
        const replayPayload = (await replayResponse.json()) as {
          events: SessionEvent[];
        };
        return replayPayload.events;
      },
      reconnect
    };
  }

  private openStream(
    sessionId: string,
    since: number,
    onEvent: (event: SessionEvent) => void,
    onError: (error: Error) => void
  ): EventSource {
    const streamUrl = `${this.baseUrl}/sessions/${sessionId}/stream?since=${since}`;
    const source = new EventSource(streamUrl);

    source.onmessage = (message) => {
      try {
        const parsed = JSON.parse(message.data) as SessionEvent;
        onEvent(parsed);
      } catch (error) {
        onError(error as Error);
      }
    };

    source.onerror = () => {
      onError(new Error('Stream connection failed'));
    };
    return source;
  }
}
