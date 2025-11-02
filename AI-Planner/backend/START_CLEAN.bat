@echo off
echo ================================
echo   AI TRIP PLANNER - CLEAN START
echo ================================
echo.
echo Starting backend with clean configuration...
echo All problem services removed!
echo.
python -m uvicorn main:app --reload --port 8000
