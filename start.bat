@echo off
echo Starting YouTube AI Knowledge Hub...
echo.

cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    cd backend
    pip install -r requirements.txt
    cd ..
) else (
    call venv\Scripts\activate.bat
)

cd backend

echo Checking dependencies...
python -c "import flask, yt_dlp, whisper, google.genai; print('All dependencies OK')" 2>nul
if errorlevel 1 (
    echo ERROR: Missing dependencies. Installing...
    pip install -r requirements.txt
)

echo Starting Flask server...
echo Open http://127.0.0.1:5000 in your browser
echo Press Ctrl+C to stop
echo.

python app.py