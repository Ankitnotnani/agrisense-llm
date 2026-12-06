@echo off
echo Starting AgriSense backend on http://localhost:8000
echo (Needs Ollama running with llama3.1:8b pulled, or set MODEL_PROVIDER=groq with GROQ_API_KEY)
cd backend
uvicorn app.main:app --port 8000
pause
