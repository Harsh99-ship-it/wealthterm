#!/bin/bash
echo "Starting WealthTerm..."
echo ""

# Start backend
cd backend
source venv/bin/activate 2>/dev/null || python -m venv venv && source venv/bin/activate
pip install -r requirements.txt -q
uvicorn app.main:app --reload --port 8000 &
BACKEND_PID=$!
echo "Backend running at http://localhost:8000 (PID: $BACKEND_PID)"

# Start frontend
cd ../frontend
npm install -q
npm run dev &
FRONTEND_PID=$!
echo "Frontend running at http://localhost:5173 (PID: $FRONTEND_PID)"

echo ""
echo "WealthTerm is live! Open http://localhost:5173"
echo "Press Ctrl+C to stop both servers."
wait
