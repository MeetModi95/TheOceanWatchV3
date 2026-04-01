#!/usr/bin/env bash

echo "🚀 Starting Coral Reef Dashboard..."

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Activate venv
source "$ROOT_DIR/.venv/bin/activate"

# Start backend
echo "🧠 Starting backend..."
cd "$ROOT_DIR/apps/api"
uvicorn app.main:app --reload --port 8000 &

BACKEND_PID=$!

# Start frontend
echo "🌐 Starting frontend..."
cd "$ROOT_DIR/apps/web"
npm run dev &

FRONTEND_PID=$!

echo ""
echo "✅ Running:"
echo "Backend → http://127.0.0.1:8000"
echo "Frontend → http://localhost:5173"
echo ""
echo "Press CTRL+C to stop everything"

# Wait so script doesn't exit
wait $BACKEND_PID $FRONTEND_PID