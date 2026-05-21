# ChalkAI Production Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    CHALKAI MVP PRODUCTION                   │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────┐
│         VERCEL FRONTEND              │
│    (Next.js App Router, React 19)    │
└───────────────┬──────────────────────┘
                │
                ↓
    ┌───────────────────────┐
    │  NEXT_PUBLIC_API_URL  │
    │ (prod backend domain) │
    └───────────┬───────────┘
                │
                ↓
┌──────────────────────────────────────┐
│    RENDER/RAILWAY/FLY BACKEND        │
│   (FastAPI, Python 3.12, Uvicorn)   │
└──────────────────────────────────────┘
```

## Frontend Architecture

```
BROWSER (localhost:3000 / https://chalkai.vercel.app)
│
├─ <ErrorBoundary>  (catches unhandled errors)
│  │
│  ├─ EnvValidator  (validates NEXT_PUBLIC_API_URL)
│  ├─ ThemeBridge   (CSS variable setup)
│  │
│  ├─ LAYOUT
│  │  └─ TopBar + AppShell
│  │
│  ├─ MAIN PAGE (3-column studio)
│  │  │
│  │  ├─ Column 1: INPUT
│  │  │  ├─ QuestionPanel (autosave every 30s)
│  │  │  ├─ ModeSelector (teacher|friend|mentor|interviewer|beginner)
│  │  │  ├─ DepthSelector (simple|brief|standard|long|deep)
│  │  │  ├─ GenerateButton (starts session)
│  │  │  ├─ ExportControls (PNG|PDF|JSON)
│  │  │  └─ PlaybackControls (pause|resume|cancel)
│  │  │
│  │  ├─ Column 2: BOARD
│  │  │  ├─ BlackboardStage (canvas rendering)
│  │  │  └─ SessionOverview (stats)
│  │  │
│  │  └─ Column 3: STATUS
│  │     ├─ SessionStatus (session ID, status)
│  │     ├─ SessionControls (buttons)
│  │     ├─ StreamingPanel (live updates)
│  │     └─ ReplayControls (since parameter)
│  │
│  └─ <ToastContainer>  (notifications)
```

## Frontend State Management

```
ZUSTAND SESSION STORE
│
├─ Input State
│  ├─ question: string
│  ├─ mode: TeachingMode
│  ├─ depth: ExplanationDepth
│  └─ theme: ThemeName
│
├─ Runtime State
│  ├─ sessionId: string | null
│  ├─ status: "idle" | "running" | "paused" | "completed" | "error"
│  ├─ runtime: RuntimeState (patches, timeline, steps)
│  ├─ lastSeq: number (event sequence)
│  ├─ error: string | null
│  └─ isBusy: boolean
│
├─ Actions
│  ├─ startSession() → SessionClient.start() → LiveSessionRuntime
│  ├─ pauseSession() → LiveSessionRuntime.pause()
│  ├─ resumeSession() → LiveSessionRuntime.resume()
│  ├─ cancelSession() → LiveSessionRuntime.cancel() [clears autosave]
│  ├─ replaySession(since) → LiveSessionRuntime.replay(since)
│  ├─ autosaveDraft() → localStorage (draft-TIMESTAMP)
│  ├─ restoreFromDraft(draft) → set question/mode/depth
│  └─ restoreLastSession() → hydrate runtime from localStorage
│
└─ Persistence
   ├─ localStorage["chalkai:drafts"] ← 50 most recent drafts
   └─ localStorage["chalkai:sessions"] ← 10 most recent snapshots
```

## Frontend Streaming Pipeline

```
UI Event: Generate Button Click
│
└─ store.startSession()
   │
   ├─ Create LiveSessionRuntime(client, onUpdate, onError)
   │
   ├─ runtime.start(request)
   │  │
   │  └─ SessionClient.startSession()
   │     │
   │     └─ POST /sessions/start
   │        │
   │        └─ Returns { session_id, status: "running" }
   │
   ├─ runtime._startStream()
   │  │
   │  ├─ EventSource GET /sessions/{id}/stream?since=0
   │  │  │
   │  │  └─ Emits SessionEvent (seq, type, data, timestamp)
   │  │     Types: "session", "plan", "prompt", "stream", "done", "error"
   │  │
   │  └─ For each event:
   │     │
   │     ├─ runtime.applyEvent(event)
   │     │  │
   │     │  └─ StreamRuntime.apply() updates internal state
   │     │
   │     ├─ saveSessionSnapshot() → localStorage (auto)
   │     │
   │     └─ onUpdate(nextState) callback
   │        │
   │        └─ store.setState({ runtime, status, lastSeq })
   │           │
   │           └─ Re-render subscribed components
   │
   └─ On error/disconnect:
      │
      ├─ onError(error) → store.setState({ error })
      │
      └─ SessionClient.reconnect(since)
         │
         └─ GET /sessions/{id}/stream?since=LAST_SEQ
            │
            └─ Resume from last event
```

## Backend Architecture

```
RENDER/RAILWAY/FLY BACKEND (localhost:8000 / https://api.chalkai.com)
│
├─ Health Check Endpoint
│  └─ GET /health
│     ├─ memory_percent, cpu_percent, uptime_seconds
│     └─ active_sessions, memory_mb
│
├─ Session Management
│  ├─ POST /sessions/start
│  │  ├─ Create SessionState in ACTIVE_SESSIONS dict
│  │  └─ Return { session_id, running: true }
│  │
│  ├─ GET /sessions/{id}/stream?since=N
│  │  ├─ Open Server-Sent-Events (SSE) connection
│  │  ├─ Yield SessionEvent for each seq > since
│  │  └─ Include heartbeat events
│  │
│  ├─ GET /sessions/{id}/replay?since=N
│  │  ├─ Return historical events (no streaming)
│  │  └─ Used for deterministic replay
│  │
│  ├─ POST /sessions/{id}/pause
│  ├─ POST /sessions/{id}/resume
│  └─ POST /sessions/{id}/cancel
│     └─ Append "done" event if missing
│
├─ Lesson Generation Pipeline
│  ├─ stream_executor.py
│  │  ├─ Parse user question
│  │  ├─ Call Gemini API for streaming
│  │  ├─ Emit "stream" events (seq: 3, 4, 5, ...)
│  │  └─ Catch & redact API key errors
│  │
│  └─ lesson_executor.py
│     ├─ Execute lesson plan
│     ├─ Apply patches to BoardState
│     └─ Emit "patch" events
│
├─ Memory Management
│  ├─ ACTIVE_SESSIONS: Dict[session_id, SessionState]
│  ├─ Background task: cleanup_expired_sessions() every 5min
│  │  └─ Remove sessions idle >1 hour
│  └─ Stats available via /health endpoint
│
├─ Logging & Monitoring
│  ├─ setup_logging() → stdout/stderr
│  ├─ Structured: timestamp | logger | level | message
│  ├─ API key redaction via regex: (key=)[^&\s]+
│  └─ All events logged to platform logs
│
├─ Streaming Resilience
│  ├─ Timeout protection: 30s per stream
│  ├─ Retry logic: up to 3 retries
│  ├─ Heartbeat events: every 5s
│  └─ Error propagation: send error events to client
│
└─ Error Handling
   ├─ Try/catch wraps Gemini API calls
   ├─ Error message sanitization (redact API key)
   ├─ Return { type: "error", data: sanitized_error }
   └─ Client receives error, shows toast notification
```

## Data Flow: Session Event Sequencing

```
Session Lifecycle:
0. Initialize → seq=0, status="idle"
1. User asks question
2. POST /sessions/start → seq=1, type="session"
3. Gemini plan request → seq=2, type="plan"
4. Prompt generation → seq=3, type="prompt"
5-N. Streaming chunks → seq=4..N, type="stream"
N+1. Done → seq=N+1, type="done"
(Optional) Error → seq=N+2, type="error"

Deterministic Replay:
- Client saves: sessionId, lastSeq, runtimeState
- On restore: GET /sessions/{id}/stream?since=lastSeq
- Receives only events with seq > lastSeq
- Applies same patches → same final state
- Perfect replay every time
```

## Performance Optimization Stack

```
FRONTEND
├─ Component Memoization
│  ├─ React.memo(Component, customCompare)
│  └─ useMemo / useCallback for derived state
│
├─ Code Splitting
│  ├─ Dynamic imports for features
│  └─ Route-based splitting via Next.js
│
├─ Streaming Batching
│  ├─ Debounce rapid patch updates
│  └─ Batch updates in 5-10ms windows
│
└─ Bundle Optimization
   ├─ Production build: ~250KB gzipped
   ├─ Source maps disabled in production
   └─ Tree-shaking enabled

BACKEND
├─ Session Cleanup
│  ├─ Automatic eviction after 1h
│  ├─ Memory stable across uptime
│  └─ ~1000 concurrent sessions max
│
├─ Streaming Efficiency
│  ├─ SSE (Server-Sent-Events)
│  ├─ Long-lived HTTP connection
│  └─ Minimal overhead per event
│
└─ Resource Management
   ├─ Health checks monitor memory
   └─ Background cleanup every 5min
```

## Export Architecture (Runtime-Derived)

```
Export Systems (Non-Destructive)
│
├─ PNG Export
│  ├─ HTML2Canvas captures board DOM
│  ├─ Scale 2x for HD quality
│  └─ User clicks download
│
├─ PDF Export
│  ├─ HTML2Canvas → PNG
│  ├─ jsPDF embeds PNG + metadata
│  │  ├─ Topic: question
│  │  ├─ Mode: teaching style
│  │  ├─ Depth: explanation level
│  │  └─ Timestamp: when created
│  └─ Auto-filename: chalkai-board-TIMESTAMP.pdf
│
└─ JSON Export (Runtime)
   ├─ Serialize entire RuntimeState
   │  ├─ steps, timeline, patches
   │  ├─ lastSeq, status
   │  └─ all metadata
   └─ User can replay/debug
```

## Persistence Architecture (Deterministic)

```
localStorage Structure
│
├─ chalkai:drafts (Array<SessionDraft>)
│  ├─ Max 50 retained
│  ├─ Auto-prune oldest
│  └─ Format: { id, question, mode, depth, timestamps }
│
└─ chalkai:sessions (Array<SessionSnapshot>)
   ├─ Max 10 retained
   ├─ Auto-save on each event
   └─ Format: { sessionId, status, lastSeq, runtimeState, timestamp }

Restore Flow:
1. App loads → check localStorage
2. Load latest session snapshot
3. GET /sessions/{id}/stream?since=lastSeq
4. Re-apply patches from lastSeq onward
5. UI updates to saved state
6. User can continue or replay
```

## Deployment Topology

```
┌──────────────────────────────────────────────────────────┐
│                  PRODUCTION DEPLOYMENT                   │
└──────────────────────────────────────────────────────────┘

┌─────────────────────────────────┐
│    GitHub (Source Control)      │
│  (push main branch)             │
└──────────────┬──────────────────┘
               │
        ┌──────┴──────┐
        ↓             ↓
   ┌─────────┐   ┌────────────┐
   │ VERCEL  │   │  RENDER    │
   │         │   │ (or Railway)│
   │Frontend │   │ Backend    │
   │ Build   │   │ Build      │
   └────┬────┘   └─────┬──────┘
        │              │
        ↓              ↓
   https://      https://
   chalkai      chalkai-api
   .vercel      .onrender
   .app         .com
        │              │
        └──────┬───────┘
               ↓
          User Browser
          (Access app)

Environment Variables:

VERCEL:
├─ NEXT_PUBLIC_API_URL=https://chalkai-api.onrender.com
└─ NEXT_PUBLIC_VERSION=1.0.0

RENDER:
├─ GEMINI_API_KEY=...
├─ GEMINI_MODEL=gemini-2.0-flash-exp
├─ GEMINI_BASE_URL=...
├─ GEMINI_TIMEOUT_S=30
└─ GEMINI_MAX_RETRIES=3
```

## Monitoring & Observability

```
┌──────────────────────────────────┐
│  PRODUCTION MONITORING STACK     │
└──────────────────────────────────┘

Frontend Monitoring:
├─ Browser Console Errors
├─ Performance Metrics (Core Web Vitals)
├─ Error Boundary Catches
└─ Analytics Events (custom)

Backend Monitoring:
├─ /health Endpoint (every 60s)
│  ├─ memory_percent, cpu_percent
│  ├─ open_files, uptime_seconds
│  └─ active_sessions, memory_mb
├─ Stdout/stderr Logs
│  ├─ Structured: timestamp | logger | level | msg
│  ├─ Redacted: API keys removed
│  └─ Platform capture: Vercel/Render/Railway logs
└─ Event Tracking (optional)
   ├─ session:start
   ├─ session:complete
   ├─ export:png
   ├─ export:pdf
   └─ error:*

Alerts (recommended setup):
├─ Memory > 80% → restart service
├─ Error rate > 5% → notify team
├─ Response time > 2s → investigate
└─ Health check failures → page oncall
```

## Security Architecture

```
┌──────────────────────────────────┐
│    SECURITY HARDENING            │
└──────────────────────────────────┘

Frontend:
├─ Content Security Policy (next.config.js)
├─ X-Frame-Options: DENY
├─ X-Content-Type-Options: nosniff
├─ X-XSS-Protection: 1; mode=block
├─ Referrer-Policy: strict-origin-when-cross-origin
└─ Environment Validation (validateEnv)

Backend:
├─ CORS configured for frontend origin
├─ API key redaction in error logs
├─ Regex: (key=)[^&\s]+
├─ No sensitive data in logs
├─ Health endpoint (public, metrics only)
└─ Input validation via Pydantic

Data:
├─ User data: localStorage (device-only)
├─ Session state: in-memory (no persistence to DB)
├─ Backups: localStorage sync via browser storage
└─ HTTPS only (enforced by Vercel/Render)
```

## Scalability Roadmap

```
Phase 1: MVP (CURRENT)
├─ Single instance backend
├─ In-memory session storage
└─ Max ~1000 concurrent sessions

Phase 2: Scaling (Next)
├─ Redis for session storage
├─ Multiple backend instances
├─ Load balancer
└─ Max ~10k concurrent sessions

Phase 3: Enterprise
├─ PostgreSQL for persistence
├─ Message queue (Redis/RabbitMQ)
├─ CDN for assets
├─ Distributed tracing
└─ Max ~100k+ concurrent sessions

Phase 4: Global
├─ Multi-region deployment
├─ Geographic load balancing
├─ Data residency options
└─ SLA guarantees
```

---

**Status**: Production-ready MVP with all hardening systems implemented.
**Next**: Deploy to Vercel + Render, monitor metrics, iterate on Phase 2 features.
