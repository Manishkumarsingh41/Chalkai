# Deployment Guides

## Local Development

### Prerequisites
- Python 3.12+
- Node.js 20+
- npm
- Docker (optional)

### Setup

```bash
# Frontend
cd apps/web
npm install
npm run dev

# Backend (in new terminal)
cd apps/api
pip install -r requirements.txt
python -m uvicorn app.main:app --reload
```

### Environment
Copy `.env.example` to local `.env` files:
- `apps/web/.env.local`
- `apps/api/.env`

## Production Deployment

### Frontend (Vercel)

1. Connect GitHub repo to Vercel
2. Set environment variables:
   - `NEXT_PUBLIC_API_URL` → your backend URL
3. Deploy

```bash
npm run build  # Build locally
npm run start  # Test production build
```

### Backend (Render/Railway/Fly)

1. Set environment variables in deployment platform:
   - `GEMINI_API_KEY`
   - `GEMINI_MODEL`
   - `GEMINI_BASE_URL`
   - `GEMINI_TIMEOUT_S`
   - `GEMINI_MAX_RETRIES`

2. Deploy:
   ```bash
   # Using Dockerfile
   docker build -t chalkai-api .
   docker run -e GEMINI_API_KEY=... chalkai-api
   ```

### Docker Compose (Local)

```bash
# Requires .env file with GEMINI_API_KEY
docker-compose up
```

## Monitoring

- Backend health: `GET /health`
- Session memory: Monitored in logs
- Error logs: Check stderr/stdout

## Performance

- Session timeout: 1 hour (configurable)
- Streaming timeout: 30 seconds
- Max retries: 3 per stream

## Troubleshooting

**Rate Limit (429)**: Reduce batch size or request frequency
**Memory spike**: Check active session count, restart if needed
**Stream disconnect**: Client auto-reconnects with `since` parameter
