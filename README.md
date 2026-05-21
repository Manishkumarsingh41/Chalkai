# ChalkAI Monorepo

Rendering-first architecture for ChalkAI. AI emits structured JSON DSL, and the board engine renders it.

## Stack
- TurboRepo + pnpm workspaces
- Next.js 15 (App Router)
- FastAPI (modular, websocket-ready)
- TypeScript + Tailwind

## Structure
- apps/web: Next.js frontend
- apps/api: FastAPI backend
- packages/shared-types: shared TypeScript contracts
- packages/ui: UI primitives
- packages/board-engine: rendering engine core

## Setup

```bash
pnpm install
pnpm prepare
```

## Dev

```bash
pnpm dev
```

## Lint + Typecheck

```bash
pnpm lint
pnpm typecheck
```

## API (local)

```bash
cd apps/api
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Web (local)

```bash
cd apps/web
pnpm dev
```
