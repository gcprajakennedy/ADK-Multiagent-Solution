@echo off
echo ================================================================================
echo   AI Trip Planner - Conversational Edition with Vertex AI
echo ================================================================================
echo.
echo This will start the backend with Vertex AI Reasoning Engine
echo.
echo Press Ctrl+C to stop the backend when needed
echo.
pause

cd backend

echo.
echo Cleaning Python cache...
rmdir /s /q __pycache__ 2>nul
rmdir /s /q app\__pycache__ 2>nul
rmdir /s /q app\api\__pycache__ 2>nul
rmdir /s /q app\api\v1\__pycache__ 2>nul

echo.
echo ================================================================================
echo Starting Backend with Vertex AI Reasoning Engine...
echo ================================================================================
echo.

python -m uvicorn main_vertex:app --reload --port 8000

pause
