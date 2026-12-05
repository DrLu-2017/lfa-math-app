@echo off
setlocal
echo [1/3] Checking Python virtual environment...
if exist ".venv\Scripts\python.exe" goto install

where py >nul 2>nul
if not errorlevel 1 (
    py -m venv .venv
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo ERROR: Python 3 was not found. Install Python and enable the Python launcher or add Python to PATH.
        pause
        exit /b 1
    )
    python -m venv .venv
)

if errorlevel 1 (
    echo ERROR: Could not create the virtual environment.
    pause
    exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
    echo ERROR: The virtual environment was not created successfully.
    pause
    exit /b 1
)

:install
echo [2/3] Installing or updating dependencies...
".venv\Scripts\python.exe" -m pip install -r requirements.txt -q
if errorlevel 1 (
    echo ERROR: Dependency installation failed.
    pause
    exit /b 1
)

echo [3/3] Starting Streamlit development server...
".venv\Scripts\python.exe" -m streamlit run app.py --server.port 8501
pause
