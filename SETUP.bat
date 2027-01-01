@echo off
setlocal
cd /d "%~dp0"
echo Setting up BriefReady AI in this folder. Existing projects will not be changed.
if not exist ".venv\Scripts\python.exe" (
  if exist "D:\BriefReady-AI\.venv\Scripts\python.exe" (
    "D:\BriefReady-AI\.venv\Scripts\python.exe" -m venv .venv
  ) else (
    python -m venv .venv
  )
  if errorlevel 1 goto fail
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto fail
if not exist ".env" (
  if exist "D:\BriefReady-AI\.env" copy /Y "D:\BriefReady-AI\.env" ".env" >nul
)
if not exist ".env" echo No private .env found. Guided demo works; live mode requires your existing private .env.
echo.
echo Setup complete. Run START.bat.
exit /b 0
:fail
echo Setup failed. Please review the error above. Existing projects were not changed.
exit /b 1
