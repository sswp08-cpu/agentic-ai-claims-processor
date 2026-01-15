@echo off
echo ========================================
echo  Agentic Claims Processing Application
echo ========================================
echo.

REM Get the directory of this script
cd /d "%~dp0"

echo [0/3] Cleaning up existing processes...
echo      Stopping Python...
taskkill /F /IM python.exe >nul 2>&1
echo      Stopping Node...
taskkill /F /IM node.exe >nul 2>&1
echo      Waiting for ports to release...
timeout /t 3 /nobreak >nul
echo      Done.
echo.

echo [1/3] Starting Backend (FastAPI on port 8000)...
start "Backend - FastAPI" cmd /k "cd /d "%~dp0" && python src/api.py"
echo      Waiting for backend to initialize...
timeout /t 5 /nobreak >nul
echo      Done.
echo.

echo [2/3] Starting Frontend (Next.js on port 3000)...
start "Frontend - Next.js" cmd /k "cd /d "%~dp0frontend" && npm run dev"
echo      Waiting for frontend to initialize...
timeout /t 8 /nobreak >nul
echo      Done.
echo.

echo [3/3] Opening browser...
start http://localhost:3000

echo.
echo ========================================
echo  Application Started Successfully!
echo ========================================
echo.
echo  Backend:  http://localhost:8000
echo  Frontend: http://localhost:3000
echo.
echo  To stop: Close the "Backend" and "Frontend" terminal windows.
echo.
echo Press any key to close this launcher window...
pause >nul
