@echo off
echo ========================================
echo SadTalker 2025 Setup Script
echo ========================================
echo.

echo Checking Python installation...
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo Python found. Checking version...
python -c "import sys; print('Python version:', sys.version)" 2>nul
if errorlevel 1 (
    echo ERROR: Python version check failed
    pause
    exit /b 1
)

echo.
echo Creating virtual environment...
python -m venv sadtalker_env
if errorlevel 1 (
    echo ERROR: Failed to create virtual environment
    pause
    exit /b 1
)

echo.
echo Activating virtual environment...
call sadtalker_env\Scripts\activate.bat
if errorlevel 1 (
    echo ERROR: Failed to activate virtual environment
    pause
    exit /b 1
)

echo.
echo Upgrading pip...
python -m pip install --upgrade pip

echo.
echo Installing PyTorch...
echo Choose your PyTorch installation:
echo 1. CUDA 11.8+ (GPU support)
echo 2. CPU only
set /p choice="Enter your choice (1 or 2): "

if "%choice%"=="1" (
    echo Installing PyTorch with CUDA support...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
) else (
    echo Installing PyTorch for CPU...
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
)

echo.
echo Installing SadTalker requirements...
pip install -r requirements.txt
if errorlevel 1 (
    echo WARNING: Some packages failed to install. You may need to install them manually.
)

echo.
echo Checking for FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo WARNING: FFmpeg not found in PATH
    echo Please install FFmpeg from https://ffmpeg.org/download.html
    echo Or use: conda install ffmpeg
) else (
    echo FFmpeg found.
)

echo.
echo ========================================
echo Setup completed!
echo ========================================
echo.
echo Next steps:
echo 1. Download models: bash scripts/download_models.sh
echo 2. Run SadTalker: python launcher.py
echo.
echo To activate the environment in the future:
echo sadtalker_env\Scripts\activate
echo.
pause 