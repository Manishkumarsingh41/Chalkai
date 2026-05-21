# ChalkAI Developer Onboarding Guide

Welcome to ChalkAI! This guide will get you up to speed quickly.

## 5-Minute Setup

```bash
# 1. Clone repository
git clone https://github.com/your-org/chalkai.git
cd chalkai

# 2. Setup environment
cp .env.example .env.local

# 3. Start services
docker-compose up

# 4. Open in browser
open http://localhost:3000
```

Done! App is running locally.

---

## Understanding the Codebase

### Architecture (High Level)
- **Frontend**: Next.js React app (TypeScript)
- **Backend**: FastAPI Python server
- **Communication**: SSE (Server-Sent-Events) for streaming
- **State**: Zustand for frontend, in-memory dict for backend

### What ChalkAI Does
1. User asks a question
2. Backend calls Gemini AI
3. AI generates lesson plan + streaming content
4. Frontend displays interactive lesson on "board"
5. User can pause, resume, export, or replay lesson

### Key Concepts

**Session**: A single lesson (question → completion)
- Identified by `session_id` (UUID)
- Status: idle → running → paused → completed/cancelled
- Events: sequence of updates (seq 1, 2, 3, ...)

**Patch**: A board update (draw, erase, text, etc.)
- Deterministic: same patches = same result
- Sequenced: seq number for ordering
- Replayable: can replay from any point

**Runtime**: In-memory representation of lesson
- `steps`: Major lesson sections
- `timeline`: Events that occurred
- `patches`: All drawing operations
- `lastSeq`: Last event processed

---

## Project Structure

```
chalkai/
├── apps/
│   ├── api/                 # FastAPI backend
│   │   ├── src/app/
│   │   │   ├── main.py      # Entry point
│   │   │   ├── api/
│   │   │   │   ├── routes/  # Endpoints
│   │   │   │   └── routers/ # Health, WebSocket, etc.
│   │   │   └── core/        # Business logic
│   │   │       ├── logging.py
│   │   │       ├── memory.py
│   │   │       ├── monitoring.py
│   │   │       └── streaming.py
│   │   └── requirements.txt
│   │
│   └── web/                 # Next.js frontend
│       ├── src/
│       │   ├── app/         # Next.js App Router
│       │   │   ├── page.tsx # Main page
│       │   │   └── layout.tsx
│       │   ├── features/    # Feature modules
│       │   │   ├── board/      # Canvas rendering
│       │   │   ├── export/     # PNG/PDF export (NEW)
│       │   │   ├── notifications/ # Toast system (NEW)
│       │   │   ├── performance/ # Error boundary (NEW)
│       │   │   ├── session/  # Zustand store
│       │   │   └── ...
│       │   ├── lib/         # Utilities
│       │   │   ├── env.ts       # Env config (NEW)
│       │   │   ├── export.ts    # Export functions (NEW)
│       │   │   └── persistence.ts # localStorage (NEW)
│       │   ├── hooks/       # React hooks
│       │   │   ├── analytics.ts  # Event tracking (NEW)
│       │   │   └── performance.ts # Perf utilities (NEW)
│       │   └── components/  # UI components
│       └── package.json
│
├── .env.example             # Env template
├── docker-compose.yml       # Local orchestration
├── ARCHITECTURE.md          # System design
├── PRODUCTION_STRATEGY.md   # Strategy doc
├── DEPLOYMENT.md            # Deploy guide
├── IMPLEMENTATION_GUIDE.md  # Feature guide
└── QUICK_REFERENCE.md       # Command reference
```

---

## Common Development Tasks

### Add a New Feature

1. **Create feature directory** under `src/features/`
   ```
   src/features/my-feature/
   ├── MyFeature.tsx      # Main component
   ├── store.ts           # Zustand store (if needed)
   └── utils.ts           # Helper functions
   ```

2. **Create tests** (if applicable)
   ```
   src/features/my-feature/__tests__/
   └── MyFeature.test.tsx
   ```

3. **Export from feature index**
   ```typescript
   // src/features/my-feature/index.ts
   export { default as MyFeature } from './MyFeature';
   ```

4. **Import in page or component**
   ```typescript
   import { MyFeature } from '@/features/my-feature';
   ```

### Fix a Bug

1. **Find the file** using grep or IDE search
   ```bash
   grep -r "function_name" apps/
   ```

2. **Add a test** that fails with the bug
   ```typescript
   it('should handle edge case', () => {
     // ...
   });
   ```

3. **Fix the bug**
   ```typescript
   // Change logic here
   ```

4. **Verify test passes**
   ```bash
   npm run test
   ```

### Improve Performance

1. **Identify bottleneck** using browser DevTools
2. **Apply optimization**:
   - Wrap component: `memo(MyComponent)`
   - Memoize value: `useMemo(() => ..., [deps])`
   - Debounce value: `useDebounce(value, 300)`
3. **Measure improvement** before/after
4. **Document** in component comment

### Add Analytics Event

```typescript
import { trackEvent } from '@/hooks/analytics';

// In your component
trackEvent('feature:used', { mode: 'teacher', depth: 'standard' });
```

### Test Export Functionality

```typescript
import { exportPNG, exportPDF } from '@/lib/export';

// In your component
const handleExport = async () => {
  try {
    await exportPNG(boardRef.current, 'board.png');
  } catch (error) {
    console.error('Export failed:', error);
  }
};
```

### Access Persistence

```typescript
import { saveDraft, loadDrafts, saveSessionSnapshot } from '@/lib/persistence';

// Save draft
saveDraft({
  id: `draft-${Date.now()}`,
  question: 'What is photosynthesis?',
  mode: 'teacher',
  depth: 'standard',
  createdAt: Date.now(),
  updatedAt: Date.now()
});

// Load drafts
const drafts = loadDrafts();
drafts.forEach(draft => console.log(draft.question));

// Save snapshot
saveSessionSnapshot({
  sessionId: session.id,
  status: 'running',
  lastSeq: 42,
  runtimeState: runtime,
  timestamp: Date.now()
});
```

---

## Code Style & Conventions

### Frontend (TypeScript/React)

```typescript
// File: apps/web/src/features/my-feature/MyFeature.tsx
'use client';  // Mark as client component

import { useState, useCallback } from 'react';
import { useSessionStore } from '@/features/session/store';
import { useNotificationStore } from '@/features/notifications/store';

// Use explicit typing
interface Props {
  title: string;
  onClose: () => void;
}

export default function MyFeature({ title, onClose }: Props) {
  // Hooks first
  const [count, setCount] = useState(0);
  const store = useSessionStore();
  const addToast = useNotificationStore(s => s.addToast);

  // Then handlers
  const handleClick = useCallback(() => {
    setCount(c => c + 1);
    addToast('info', 'Clicked!');
  }, [addToast]);

  // Finally render
  return (
    <button onClick={handleClick}>
      {title}: {count}
    </button>
  );
}
```

**Key Rules**:
- `'use client'` at top of client components
- Type all props explicitly
- Hooks at top of component
- Use `useCallback` for handlers
- Import from `@/` prefix (not relative)

### Backend (Python)

```python
# apps/api/src/app/core/my_feature.py
from typing import Optional
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)

class MyRequest(BaseModel):
    """Request schema with type hints."""
    question: str
    mode: str

async def process_request(req: MyRequest) -> dict:
    """Process user request."""
    try:
        result = await some_async_operation(req.question)
        return {"status": "success", "data": result}
    except Exception as e:
        logger.error(f"Failed to process: {e}")
        # Redact sensitive data before returning
        return {"status": "error", "data": "Processing failed"}
```

**Key Rules**:
- Type all function params and returns
- Use `async`/`await` for async operations
- Log errors with context
- Redact API keys in error messages
- Use Pydantic for request/response schemas

---

## Debugging Tips

### Frontend Debugging

```typescript
// Add console logs
console.log('Current state:', store);

// Use React DevTools
// Chrome: Extensions → React Developer Tools
// Look at component tree, props, hooks

// Use Network tab
// Check /sessions/{id}/stream for SSE events
// Verify NEXT_PUBLIC_API_URL is correct

// Check localStorage
// DevTools → Application → Storage → localStorage
// Look for chalkai:drafts and chalkai:sessions

// Check for errors
// DevTools → Console
// Look for red error messages
```

### Backend Debugging

```python
# Add logging
logger.info(f"Processing session {session_id}")
logger.error(f"Error: {e}", exc_info=True)

# Print variables
print(f"DEBUG: patches = {patches}")

# Check environment
import os
print(f"API_KEY set: {bool(os.getenv('GEMINI_API_KEY'))}")

# Health check
curl http://localhost:8000/health

# View logs
docker-compose logs -f backend
```

---

## Testing

### Frontend Testing

```bash
# Run tests
npm run test

# Type check
npm run typecheck

# Lint
npm run lint
```

### Backend Testing

```bash
# Run tests
python -m pytest tests/

# Type check
python -m mypy .

# Lint
python -m ruff check .
python -m ruff format .  # Auto-format
```

### Manual Testing

1. **Start local services**
   ```bash
   docker-compose up
   ```

2. **Test in browser**
   - Open http://localhost:3000
   - Create session
   - Export as PNG/PDF
   - Check autosave
   - Test error handling (disable network)

3. **Check health**
   ```bash
   curl http://localhost:8000/health
   ```

---

## Useful Resources

### External Documentation
- [Next.js Docs](https://nextjs.org/docs)
- [React Docs](https://react.dev)
- [FastAPI Docs](https://fastapi.tiangolo.com)
- [Zustand Docs](https://github.com/pmndrs/zustand)
- [TypeScript Handbook](https://www.typescriptlang.org/docs/)

### Project Documentation
- **ARCHITECTURE.md**: System design
- **PRODUCTION_STRATEGY.md**: Strategy
- **IMPLEMENTATION_GUIDE.md**: Feature details
- **QUICK_REFERENCE.md**: Commands

### Code References
- Frontend state: `apps/web/src/features/session/store.ts`
- Backend entry: `apps/api/src/app/main.py`
- Streaming logic: `apps/api/src/app/api/routes/stream.py`

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| `Module not found` | Check import path, use `@/` prefix |
| `Type error` | Add explicit type annotations |
| `API 404` | Check backend running, verify route exists |
| `CORS error` | Check `NEXT_PUBLIC_API_URL` matches backend |
| `localStorage error` | Check browser allows storage, not incognito |
| `429 rate limit` | Gemini API limit, wait and retry |

---

## Getting Help

1. **Check documentation** (this guide, ARCHITECTURE.md)
2. **Search codebase** (IDE search, grep)
3. **Check browser console** (DevTools)
4. **Check backend logs** (docker-compose logs)
5. **Ask team** (Slack, GitHub issues)

---

## What's New (Production Features)

✨ **Just added in production hardening phase**:
- 📤 PNG/PDF export with 3 clicks
- 💾 Autosave drafts every 30s
- 📋 Session restore from previous work
- 🔔 Toast notifications for feedback
- 🛑 Error boundaries catch crashes
- 🎯 Performance optimizations
- 📊 Health monitoring endpoint
- 🐳 Docker deployment ready

See [IMPLEMENTATION_GUIDE.md](IMPLEMENTATION_GUIDE.md) for feature details.

---

## Next Steps

1. **Complete setup**: `docker-compose up`
2. **Explore codebase**: Read ARCHITECTURE.md
3. **Run tests**: `npm run test && python -m pytest tests/`
4. **Make small change**: Modify a component, see it reload
5. **Create feature**: Follow "Add a New Feature" section above

---

**Welcome to the team!** 🚀

Got questions? Check the docs or ask the team.
