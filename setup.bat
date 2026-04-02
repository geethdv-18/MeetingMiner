@echo off
setlocal EnableDelayedExpansion
echo ============================================
echo   Transcript Reader - First Time Setup
echo ============================================
echo.

REM --- Check Python ---
python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python is not installed or not in PATH.
    echo.
    set /p INSTALL_PYTHON="Would you like to download and install Python automatically? (Y/N): "
    if /i "!INSTALL_PYTHON!"=="Y" (
        echo.
        echo Downloading Python installer...
        powershell -Command "Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.12.4/python-3.12.4-amd64.exe' -OutFile '%TEMP%\python_installer.exe'"
        if errorlevel 1 (
            echo [ERROR] Failed to download Python installer.
            pause
            exit /b 1
        )
        echo Installing Python (this may take a minute^)...
        "%TEMP%\python_installer.exe" /passive InstallAllUsers=0 PrependPath=1 Include_test=0
        if errorlevel 1 (
            echo [ERROR] Python installation failed.
            pause
            exit /b 1
        )
        del "%TEMP%\python_installer.exe" >nul 2>&1
        echo [OK] Python installed. Please close and re-run this script so PATH takes effect.
        pause
        exit /b 0
    ) else (
        echo.
        echo Please install Python 3.10+ from https://www.python.org/downloads/
        echo IMPORTANT: Check "Add Python to PATH" during installation.
        pause
        exit /b 1
    )
)
echo [OK] Python found.

REM --- Create virtual environment ---
if not exist "venv" (
    echo.
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] Failed to create virtual environment.
        pause
        exit /b 1
    )
)
echo [OK] Virtual environment ready.

REM --- Install dependencies ---
echo.
echo Installing Python packages...
call venv\Scripts\pip install -r requirements.txt
if errorlevel 1 (
    echo [ERROR] Failed to install dependencies.
    pause
    exit /b 1
)
echo [OK] Python packages installed.

REM --- Read provider from config.txt ---
set PROVIDER=ollama
for /f "usebackq tokens=1,* delims==" %%a in ("config.txt") do (
    set "KEY=%%a"
    set "VAL=%%b"
    if "%%a"=="PROVIDER" set "PROVIDER=%%b"
)

REM --- Ollama setup (only if using Ollama) ---
if /i "%PROVIDER%"=="ollama" (
    echo.
    ollama --version >nul 2>&1
    if errorlevel 1 (
        echo [!] Ollama is not installed.
        echo.
        set /p INSTALL_OLLAMA="Would you like to download and install Ollama automatically? (Y/N): "
        if /i "!INSTALL_OLLAMA!"=="Y" (
            echo.
            echo Downloading Ollama installer...
            powershell -Command "Invoke-WebRequest -Uri 'https://ollama.com/download/OllamaSetup.exe' -OutFile '%TEMP%\OllamaSetup.exe'"
            if errorlevel 1 (
                echo [ERROR] Failed to download Ollama installer.
                pause
                exit /b 1
            )
            echo Installing Ollama...
            "%TEMP%\OllamaSetup.exe" /VERYSILENT /NORESTART
            if errorlevel 1 (
                echo [ERROR] Ollama installation failed.
                pause
                exit /b 1
            )
            del "%TEMP%\OllamaSetup.exe" >nul 2>&1
            echo [OK] Ollama installed. Please close and re-run this script so PATH takes effect.
            pause
            exit /b 0
        ) else (
            echo.
            echo Please install Ollama from https://ollama.com/download
            echo After installing, re-run this setup script.
            pause
            exit /b 1
        )
    )
    echo [OK] Ollama found.
    echo.
    echo Downloading the AI model (this may take several minutes on first run^)...
    ollama pull llama3.1:8b
    if errorlevel 1 (
        echo [ERROR] Failed to pull the model. Make sure Ollama is running.
        pause
        exit /b 1
    )
    echo [OK] Model ready.
)

if /i "%PROVIDER%"=="gemini" (
    echo.
    echo [OK] Using Google Gemini. Make sure your API key is set in config.txt.
)

if /i "%PROVIDER%"=="claude" (
    echo.
    echo [OK] Using Anthropic Claude. Make sure your API key is set in config.txt.
)

echo.
echo ============================================
echo   Setup complete! You can now run start.bat
echo ============================================
echo.
pause
