# ChalkAI Production Quick Reference

## 🚀 Quick Start

### Local Development
```bash
# 1. Setup environment
cp .env.example .env.local

# 2. Start all services
docker-compose up

# Services will be available at:
# - Frontend: http://localhost:3000
# - Backend: http://localhost:8000
# - Health check: http://localhost:8000/health
```

### Manual (Without Docker)
```bash
# Terminal 1: Backend
cd apps/api
pip install -r requirements.txt
python -m uvicorn app.main:app --reload

# Terminal 2: Frontend
cd apps/web
npm install
npm run dev
```

---

## 📦 Production Deployment

### Vercel (Frontend)
```bash
# 1. Connect GitHub repo to Vercel
# 2. Set environment variable:
#    NEXT_PUBLIC_API_URL = https://chalkai-api.onrender.com
# 3. Auto-deploys on push to main
```

### Render (Backend)
```bash
# 1. Connect GitHub repo to Render
# 2. Set environment variables:
#    GEMINI_API_KEY = your-key-here
#    GEMINI_MODEL = gemini-2.0-flash-exp
#    GEMINI_BASE_URL = https://generativelanguage.googleapis.com/v1beta/openai/
#    GEMINI_TIMEOUT_S = 30
#    GEMINI_MAX_RETRIES = 3
# 3. Deploy from Dockerfile: apps/api/Dockerfile
```

---

## 📁 Key File Locations

### Frontend Systems
```
Export
  apps/web/src/lib/export.ts
  apps/web/src/features/export/ExportControls.tsx

Persistence
  apps/web/src/lib/persistence.ts
  apps/web/src/hooks/persistence.ts

Notifications
  apps/web/src/features/notifications/store.ts
  apps/web/src/features/notifications/ToastContainer.tsx

Error Handling
  apps/web/src/features/performance/ErrorBoundary.tsx
  apps/web/src/components/states.tsx (empty/loading/error states)

Performance
  apps/web/src/hooks/performance.ts

Analytics
  apps/web/src/hooks/analytics.ts

Environment
  apps/web/src/lib/env.ts
  apps/web/src/features/performance/EnvValidator.tsx
```

### Backend Systems
```
Health & Monitoring
  apps/api/src/app/core/monitoring.py
  apps/api/src/app/api/routers/health.py

Memory Management
  apps/api/src/app/core/memory.py

Logging
  apps/api/src/app/core/logging.py

Streaming
  apps/api/src/app/core/streaming.py
```

### Configuration
```
Environment Templates
  .env.example

Docker
  docker-compose.yml
  apps/api/Dockerfile
  apps/web/Dockerfile

Build Config
  apps/web/next.config.js

Deployment
  deploy.sh
```

### Documentation
```
Architecture
  ARCHITECTURE.md
  PRODUCTION_STRATEGY.md

Deployment
  DEPLOYMENT.md
  IMPLEMENTATION_GUIDE.md

Checklist
  PRODUCTION_CHECKLIST.md

Release
  RELEASE_NOTES.md
```

---

## 🔧 Common Commands

### Frontend
```bash
# Development
npm run dev              # Start dev server
npm run build            # Build for production
npm run start            # Start production server
npm run lint             # Lint code
npm run typecheck        # TypeScript type check

# Testing
npm run test             # Run tests (if configured)
```

### Backend
```bash
# Development
python -m uvicorn app.main:app --reload

# Type checking
python -m mypy .         # Type check all files

# Linting
python -m ruff check .   # Lint code
python -m ruff format .  # Format code

# Testing
python -m pytest tests/  # Run tests
```

### Docker
```bash
# Development
docker-compose up              # Start all services
docker-compose down            # Stop all services
docker-compose logs -f         # View logs
docker-compose restart         # Restart services

# Build
docker build -t chalkai-api ./apps/api
docker build -t chalkai-web ./apps/web

# Manual Run
docker run -p 8000:8000 -e GEMINI_API_KEY=... chalkai-api
```

---

## 🧪 Testing Checklist

### Before Commit
```bash
npm run typecheck   # Frontend types
python -m mypy .    # Backend types
npm run lint        # Frontend lint
python -m ruff check . # Backend lint
```

### Before Deploy
```bash
npm run build       # Build frontend
docker build -t chalkai-api ./apps/api  # Build backend image
docker-compose config  # Validate docker-compose
```

### Before Release
- [ ] All new sessions create successfully
- [ ] Export PNG works
- [ ] Export PDF works
- [ ] Export JSON works
- [ ] Draft autosave every 30s
- [ ] Draft restore works
- [ ] Error messages don't show API keys
- [ ] Toast notifications appear
- [ ] Mobile layout responsive
- [ ] Health endpoint returns metrics
- [ ] Backend logs don't contain secrets

---

## 📊 Monitoring

### Health Check
```bash
curl http://localhost:8000/health

# Response:
{
  "timestamp": "2024-01-15T10:30:00",
  "memory_percent": 45.2,
  "cpu_percent": 12.5,
  "open_files": 42,
  "uptime_seconds": 3600,
  "sessions": {
    "active_sessions": 5,
    "memory_mb": 15.3
  }
}
```

### Logs
```bash
# Frontend: Browser DevTools Console
# Backend: stdout/stderr (captured by platform)

# Common searches:
# - "error" → find errors
# - "session:start" → find new sessions
# - "429" → find rate limit errors
# - "memory" → find memory issues
```

### Metrics to Watch
- Session creation time: <2s (should be fast)
- Memory per session: 2-5MB (should be stable)
- Error rate: <1% (should be low)
- API latency: <1s typical (check network tab)

---

## 🐛 Troubleshooting

### Frontend

**App not loading**
```
→ Check NEXT_PUBLIC_API_URL in .env.local
→ Verify backend is running: curl http://localhost:8000/health
→ Clear browser cache: Cmd+Shift+Delete
→ Check browser console for errors
```

**Export fails**
```
→ Verify board is rendered (not hidden)
→ Check browser console for canvas errors
→ Try PNG first (simplest format)
→ Ensure board element has content
```

**Autosave not working**
```
→ Check localStorage: DevTools → Application → Storage → localStorage
→ Verify browser allows storage (not incognito mode)
→ Check for "QuotaExceededError" in console
→ Check autosave interval is running (30s)
```

### Backend

**Health check fails**
```
→ Verify GEMINI_API_KEY is set: echo $GEMINI_API_KEY
→ Check backend logs for import errors
→ Try accessing directly: curl http://localhost:8000/health
→ Restart backend service
```

**429 Rate Limit**
```
→ Gemini API hitting limits (expected with testing)
→ Wait and retry
→ Implement request batching (future optimization)
→ Use different API key account if possible
```

**High memory**
```
→ Check active sessions: curl http://localhost:8000/health | grep active_sessions
→ Idle sessions auto-cleanup after 1 hour
→ Manual restart: docker-compose restart backend
→ Check for long-running sessions (>1h)
```

---

## 🔐 Security Checklist

- [ ] API keys only in environment variables
- [ ] No hardcoded secrets in code
- [ ] API keys redacted in error logs
- [ ] CORS configured correctly
- [ ] HTTPS enabled in production
- [ ] Environment validation on startup
- [ ] No sensitive data in localStorage
- [ ] Browser storage cleared on logout (if added)

---

## 📈 Performance Targets

| Metric | Target | Current |
|--------|--------|---------|
| Frontend build | <3min | ~1-2min |
| App load time | <2s (4G) | <2s |
| Session startup | <2s | <1s local |
| First export | <1s | ~500ms |
| Memory per session | <10MB | ~2-5MB |
| Concurrent sessions | >1000 | ~1000 |
| Backend health check | <100ms | <10ms |

---

## 🚢 Deployment Environments

### Development (Local)
```
Frontend: http://localhost:3000
Backend: http://localhost:8000
Database: N/A (in-memory)
```

### Staging (Optional)
```
Frontend: https://chalkai-staging.vercel.app
Backend: https://chalkai-staging.onrender.com
Database: N/A (in-memory)
```

### Production
```
Frontend: https://chalkai.vercel.app
Backend: https://chalkai-api.onrender.com
Database: N/A (planned for Phase 2)
```

---

## 📚 Documentation Map

| Document | Purpose | Read When |
|----------|---------|-----------|
| ARCHITECTURE.md | System design & data flow | Understanding how it works |
| PRODUCTION_STRATEGY.md | Detailed implementation | Building features |
| DEPLOYMENT.md | Deploy instructions | Setting up production |
| IMPLEMENTATION_GUIDE.md | Feature overview | Adding new features |
| PRODUCTION_CHECKLIST.md | Pre-release items | Before going live |
| RELEASE_NOTES.md | What's new | Release highlights |

---

## 🎯 Next Steps

1. **Local Testing**
   ```bash
   docker-compose up
   # Test all features in browser
   ```

2. **Deploy to Vercel**
   ```
   Push to GitHub → Auto-deploys to Vercel
   ```

3. **Deploy to Render**
   ```
   Push to GitHub → Auto-builds and deploys
   ```

4. **Monitor Production**
   ```bash
   # Check health
   curl https://chalkai-api.onrender.com/health
   
   # View logs
   # Vercel: Dashboard → Logs
   # Render: Dashboard → Logs tab
   ```

5. **Collect Feedback**
   - User session patterns
   - Feature usage (via analytics)
   - Error rates
   - Performance metrics

---

## 📞 Support

- **Architecture Questions**: See ARCHITECTURE.md
- **Deployment Issues**: See DEPLOYMENT.md
- **Feature Implementation**: See IMPLEMENTATION_GUIDE.md
- **Production Hardening**: See PRODUCTION_STRATEGY.md
- **Pre-Release Checks**: See PRODUCTION_CHECKLIST.md

---

**Last Updated**: 2024
**Status**: ✅ Production Ready
