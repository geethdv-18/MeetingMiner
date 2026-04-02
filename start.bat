@echo off
echo ============================================
echo   Transcript Reader - Starting...
echo ============================================
echo.

REM --- Check virtual environment exists ---
if not exist "venv\Scripts\python.exe" (
    echo [ERROR] Setup has not been run yet.
    echo Please double-click setup.bat first.
    echo.
    pause
    exit /b 1
)

REM --- Read provider from config.txt ---
set PROVIDER=ollama
for /f "usebackq tokens=1,* delims==" %%a in ("config.txt") do (
    if "%%a"=="PROVIDER" set "PROVIDER=%%b"
)

REM --- Start Ollama if needed ---
if /i "%PROVIDER%"=="ollama" (
    tasklist /FI "IMAGENAME eq ollama.exe" 2>nul | find /I "ollama.exe" >nul
    if errorlevel 1 (
        echo Starting Ollama...
        start "" ollama serve
        timeout /t 3 /nobreak >nul
    )
)

REM --- Launch the app ---
echo Starting the app (%PROVIDER% mode)...
echo.
echo The dashboard will open in your browser.
echo To stop the app, close this window.
echo.

REM Open browser after a short delay
start "" cmd /c "timeout /t 2 /nobreak >nul && start http://127.0.0.1:5000"

REM Run the Flask app
venv\Scripts\python app.py
