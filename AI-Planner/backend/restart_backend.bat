@echo off
echo ========================================
echo Restarting Backend with Clean State
echo ========================================
echo.

echo Killing any existing uvicorn processes...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq *uvicorn*" 2>nul
timeout /t 2 /nobreak >nul

echo.
echo Starting backend server...
python -m uvicorn main:app --reload --port 8000

pause
