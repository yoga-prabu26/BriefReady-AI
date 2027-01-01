@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Run SETUP.bat first.
  exit /b 1
)
echo Open http://127.0.0.1:8000 in your browser. Ctrl+C stops the server.
".venv\Scripts\python.exe" -m uvicorn server:app --host 127.0.0.1 --port 8000
