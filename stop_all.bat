@echo off
echo ======================================
echo  Stopping Virtual World services...
echo ======================================
echo.
taskkill /FI "WINDOWTITLE eq Backend*" /F >nul 2>&1
taskkill /FI "WINDOWTITLE eq Frontend*" /F >nul 2>&1
taskkill /F /IM "uvicorn.exe" >nul 2>&1
taskkill /F /IM "node.exe" /FI "WINDOWTITLE eq Frontend*" >nul 2>&1
echo Services stopped.
pause
