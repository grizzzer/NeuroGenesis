@echo off
echo ======================================
echo  NeuroGenesis - AI Agent Simulator
echo ======================================
echo.
echo Starting Backend and Frontend...
echo.
start "Backend" cmd /k "cd /d %~dp0backend && pip install -r requirements.txt && python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"
timeout /t 5 /nobreak >nul
start "Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
echo.
echo ======================================
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:5174
echo ======================================
echo.
echo Open http://localhost:5174 in your browser!
pause
