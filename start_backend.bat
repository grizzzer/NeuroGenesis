@echo off
echo ==============================
echo  Starting Backend Server
echo ==============================
cd /d "%~dp0backend"
pip install -r requirements.txt
echo.
echo Starting FastAPI on http://localhost:8000
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
pause
