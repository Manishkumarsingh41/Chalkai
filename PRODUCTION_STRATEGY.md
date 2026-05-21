# ChalkAI Production Strategy

## Overview

This document outlines the comprehensive production hardening strategy for ChalkAI MVP, covering export systems, persistence, performance optimization, deployment, and monitoring.

## 1. Export Architecture

### Implementation
- **PNG Export**: Uses `html2canvas` to capture board DOM, converts to PNG
- **PDF Export**: Captures PNG, embeds in PDF with `jsPDF`
- **JSON Export**: Serializes runtime state for technical replay

### Files
- `apps/web/src/lib/export.ts` - Core export utilities
- `apps/web/src/features/export/ExportControls.tsx` - UI controls

### Design Principles
1. **Runtime-Derived**: Exports only render current state, never store rendering primitives
2. **Non-Destructive**: Export doesn't modify session or runtime state
3. **User-Initiated**: Exports only happen on explicit button click
4. **Error Handling**: Graceful failures with user feedback via toast

### Performance
- PNG export: ~500ms (depends on canvas size)
- PDF export: ~800ms
- JSON export: <10ms

### Limitations
- Captures visual state only; doesn't include interactive elements
- PDF best for documentation; PNG better for social sharing
- JSON export for advanced users (technical replay)

## 2. Persistence Architecture

### Storage Layer
- **localStorage**: 5-10MB per domain (device-dependent)
- **Duration**: Retained until manual clear or browser cache clear
- **Access**: Synchronous via `localStorage` API

### Data Structures
1. **SessionDraft**: User-authored input (question, mode, depth)
2. **SessionSnapshot**: Runtime state snapshot (for restoration)

### Files
- `apps/web/src/lib/persistence.ts` - Core persistence logic
- `apps/web/src/hooks/persistence.ts` - React hooks for draft management

### Autosave Strategy
1. Autosave enabled during active session
2. Saves every 30 seconds (configurable)
3. Up to 50 drafts retained (oldest pruned)
4. Session snapshots limited to 10 (most recent retained)

### Restore Flow
1. On app load: Check `localStorage` for last session
2. User initiates session from draft or live
3. On session complete: Save snapshot for recovery

### Design Principles
1. **Deterministic**: Only persist patches/metadata, never rendering state
2. **Non-Blocking**: Persistence happens async in background
3. **Privacy**: No data sent to server; all local
4. **Recoverable**: Can restore to any prior state via patches

## 3. Performance Optimization

### Frontend Optimization

#### Component Memoization
```typescript
export default memo(MyComponent, (prev, next) => 
  prev.id === next.id && prev.status === next.status
);
```

#### Streaming Updates Debouncing
- Batch rapid patch updates (5-10ms windows)
- Reduces re-renders during high-frequency streaming

#### Code Splitting
- Dynamic imports for feature modules
- Route-based code splitting via Next.js

#### Files
- `apps/web/src/hooks/performance.ts` - Performance utilities

### Backend Optimization

#### Session Memory Management
- Automatic eviction after 1 hour idle
- Background cleanup task runs every 5 minutes
- Max session memory logged via `/health` endpoint

#### Streaming Resilience
- Timeout protection (30 seconds per stream)
- Auto-retry up to 3 times
- Heartbeat events detect stalled connections

#### Files
- `apps/api/src/app/core/memory.py` - Memory management
- `apps/api/src/app/core/streaming.py` - Streaming resilience

### Monitoring Metrics
- Session count
- Memory usage per session
- API response times
- Error rates

## 4. Error Handling & Notifications

### Error Boundary
- `ErrorBoundary.tsx` wraps entire app
- Catches unhandled exceptions
- Provides user-friendly error UI with reload option

### Toast Notifications
- `ToastContainer.tsx` manages notification lifecycle
- Types: info, success, warning, error
- Auto-dismiss after configurable duration
- Stacked display for multiple toasts

### Error Categories
1. **Network**: API unavailable, timeout
2. **Validation**: Invalid question, API response
3. **Rate Limiting**: Gemini API 429 errors
4. **Session**: Session expired, not found

### User Feedback
- Toast notifications for transient errors
- Error state UI for session failures
- Debug overlay (dev-only) shows detailed state

## 5. Deployment Strategy

### Frontend Deployment (Vercel)

#### Prerequisites
1. GitHub repo connected to Vercel
2. Environment: `NEXT_PUBLIC_API_URL`

#### Build Process
```bash
npm install
npm run build    # Optimized production build
npm run start    # Start production server locally
```

#### Configuration
- `next.config.js`: Rewrites `/api/*` to backend
- Security headers: CORS, CSP, X-Frame-Options
- Source maps disabled in production
- Minification and compression enabled

### Backend Deployment (Render/Railway/Fly)

#### Prerequisites
1. Environment variables set:
   - `GEMINI_API_KEY`
   - `GEMINI_MODEL`
   - `GEMINI_BASE_URL`
   - `GEMINI_TIMEOUT_S`
   - `GEMINI_MAX_RETRIES`

#### Build Process
```bash
# Via Dockerfile
docker build -t chalkai-api .
docker run -p 8000:8000 -e GEMINI_API_KEY=... chalkai-api
```

#### Configuration
- Health check: `GET /health` (200 = healthy)
- Auto-restart on crash
- Logging to stdout

### Docker Compose (Local Development)

```bash
# Requires GEMINI_API_KEY set
docker-compose up
```

Both services start:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## 6. Environment Management

### Variables (Frontend)
- `NEXT_PUBLIC_API_URL`: Backend base URL
- `NEXT_PUBLIC_VERSION`: Release version
- `NEXT_PUBLIC_ANALYTICS_ENDPOINT`: Optional analytics sink

### Variables (Backend)
- `GEMINI_API_KEY`: Gemini API key (required)
- `GEMINI_MODEL`: Model identifier
- `GEMINI_BASE_URL`: API endpoint
- `GEMINI_TIMEOUT_S`: Request timeout
- `GEMINI_MAX_RETRIES`: Retry count

### Validation
- `validateEnv()` checks required variables on app load
- Logs warnings in development
- Throws errors in production
- Warns if localhost in production

## 7. Production Logging

### Strategy
- Log to stdout/stderr (platform captures)
- Structured logging with timestamps
- Redacted sensitive data (API keys, tokens)
- Configurable log levels

### Log Levels
- **ERROR**: Failures, exceptions
- **WARN**: Deprecated APIs, performance issues
- **INFO**: Session lifecycle, major events
- **DEBUG**: Development-only (disabled in production)

### Sensitive Data
- Redact API keys using regex: `(key=)[^&\s]+`
- Never log full requests/responses with credentials
- Sanitize error messages before returning to client

### Files
- `apps/api/src/app/core/logging.py` - Logging configuration

## 8. Analytics & Monitoring

### Hook Infrastructure
- `useAnalytics()` hook dispatches events
- `trackEvent(name, data)` sends to analytics endpoint
- Events dispatched via CustomEvent API

### Event Types
- `session:start` - User starts lesson
- `session:complete` - Lesson completed
- `session:error` - Error occurred
- `export:png` - PNG exported
- `export:pdf` - PDF exported
- `feature:used` - Feature interaction

### Minimal Overhead
- Events fire asynchronously
- Failures don't affect UI
- Optional analytics endpoint

### Files
- `apps/web/src/hooks/analytics.ts` - Analytics hook

## 9. Scaling Considerations

### Frontend Scaling
- CDN distribution via Vercel
- Edge-cached assets
- Serverless deployment (no infrastructure management)

### Backend Scaling
- Session memory cleanup prevents OOM
- Stateless design allows multiple instances
- Load balancing across instances
- Database integration for persistence (future)

### Current Limitations
- Single instance session storage (in-memory)
- No cross-instance session sharing
- Max ~1000 concurrent sessions before cleanup needed

### Future Scaling
1. Move session state to Redis
2. Database for long-term persistence
3. Message queue for async operations
4. Distributed tracing for debugging

## 10. Pre-Release Checklist

### Code Quality
- [ ] `npm run lint` passes
- [ ] `npm run typecheck` passes
- [ ] `python -m ruff check .` passes
- [ ] `python -m mypy .` passes

### Testing
- [ ] Manual session creation (all modes/depths)
- [ ] Export all formats (PNG, PDF, JSON)
- [ ] Draft autosave/restore
- [ ] Error recovery (network failure simulation)
- [ ] Mobile responsiveness (iOS/Android)

### Security
- [ ] API keys not in logs
- [ ] CORS properly configured
- [ ] Environment validation passing
- [ ] No hard-coded secrets

### Performance
- [ ] Build completes without errors
- [ ] Frontend loads in <3s on 4G
- [ ] Session startup <2s on good connection
- [ ] Memory stable during 10-minute session

### Deployment
- [ ] Docker builds successful
- [ ] docker-compose starts both services
- [ ] Health check returns valid metrics
- [ ] Logging captures all events
