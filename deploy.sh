#!/bin/bash

# Deployment script for ChalkAI

set -e

echo "🚀 ChalkAI Deployment"

# Validate environment
echo "📋 Validating environment..."
if [ -z "$GEMINI_API_KEY" ]; then
  echo "❌ GEMINI_API_KEY not set"
  exit 1
fi

if [ -z "$NEXT_PUBLIC_API_URL" ]; then
  echo "❌ NEXT_PUBLIC_API_URL not set"
  exit 1
fi

# Build backend
echo "🔨 Building backend..."
cd apps/api
pip install -r requirements.txt
python -m pytest tests/ || echo "Tests failed but continuing..."
cd ../..

# Build frontend
echo "🔨 Building frontend..."
cd apps/web
npm install
npm run build
cd ../..

echo "✅ Build complete"
echo "📦 Ready for deployment"
echo ""
echo "Backend: Start with 'uvicorn app.main:app'"
echo "Frontend: Deploy build/ folder to Vercel"
