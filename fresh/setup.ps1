# SadTalker 2025 Setup Script for PowerShell
# Run this script in PowerShell as Administrator if needed

Write-Host "========================================" -ForegroundColor Green
Write-Host "SadTalker 2025 Setup Script" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Check Python installation
Write-Host "Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Python found: $pythonVersion" -ForegroundColor Green
    } else {
        Write-Host "✗ Python not found or not in PATH" -ForegroundColor Red
        Write-Host "Please install Python 3.8+ from https://www.python.org/downloads/" -ForegroundColor Yellow
        exit 1
    }
} catch {
    Write-Host "✗ Python not found or not in PATH" -ForegroundColor Red
    Write-Host "Please install Python 3.8+ from https://www.python.org/downloads/" -ForegroundColor Yellow
    exit 1
}

# Check Python version
Write-Host "Checking Python version..." -ForegroundColor Yellow
try {
    $version = python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>&1
    if ($LASTEXITCODE -eq 0) {
        $major, $minor = $version.Split('.')
        if ([int]$major -eq 3 -and [int]$minor -ge 8) {
            Write-Host "✓ Python version $version is compatible" -ForegroundColor Green
        } else {
            Write-Host "✗ Python version $version is not compatible (need 3.8+)" -ForegroundColor Red
            exit 1
        }
    } else {
        Write-Host "✗ Failed to check Python version" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "✗ Failed to check Python version" -ForegroundColor Red
    exit 1
}

# Create virtual environment
Write-Host "Creating virtual environment..." -ForegroundColor Yellow
try {
    python -m venv sadtalker_env
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Virtual environment created" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to create virtual environment" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "✗ Failed to create virtual environment" -ForegroundColor Red
    exit 1
}

# Activate virtual environment
Write-Host "Activating virtual environment..." -ForegroundColor Yellow
try {
    & ".\sadtalker_env\Scripts\Activate.ps1"
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Virtual environment activated" -ForegroundColor Green
    } else {
        Write-Host "✗ Failed to activate virtual environment" -ForegroundColor Red
        exit 1
    }
} catch {
    Write-Host "✗ Failed to activate virtual environment" -ForegroundColor Red
    exit 1
}

# Upgrade pip
Write-Host "Upgrading pip..." -ForegroundColor Yellow
try {
    python -m pip install --upgrade pip
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Pip upgraded" -ForegroundColor Green
    } else {
        Write-Host "⚠ Pip upgrade failed, continuing..." -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠ Pip upgrade failed, continuing..." -ForegroundColor Yellow
}

# Install PyTorch
Write-Host "Installing PyTorch..." -ForegroundColor Yellow
Write-Host "Choose your PyTorch installation:" -ForegroundColor Cyan
Write-Host "1. CUDA 11.8+ (GPU support)" -ForegroundColor White
Write-Host "2. CPU only" -ForegroundColor White
$choice = Read-Host "Enter your choice (1 or 2)"

if ($choice -eq "1") {
    Write-Host "Installing PyTorch with CUDA support..." -ForegroundColor Yellow
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
} else {
    Write-Host "Installing PyTorch for CPU..." -ForegroundColor Yellow
    pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
}

if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ PyTorch installed" -ForegroundColor Green
} else {
    Write-Host "✗ PyTorch installation failed" -ForegroundColor Red
    exit 1
}

# Install SadTalker requirements
Write-Host "Installing SadTalker requirements..." -ForegroundColor Yellow
try {
    pip install -r requirements.txt
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ Requirements installed" -ForegroundColor Green
    } else {
        Write-Host "⚠ Some packages failed to install. You may need to install them manually." -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠ Some packages failed to install. You may need to install them manually." -ForegroundColor Yellow
}

# Check for FFmpeg
Write-Host "Checking for FFmpeg..." -ForegroundColor Yellow
try {
    $ffmpegVersion = ffmpeg -version 2>&1
    if ($LASTEXITCODE -eq 0) {
        Write-Host "✓ FFmpeg found" -ForegroundColor Green
    } else {
        Write-Host "⚠ FFmpeg not found in PATH" -ForegroundColor Yellow
        Write-Host "Please install FFmpeg from https://ffmpeg.org/download.html" -ForegroundColor Yellow
        Write-Host "Or use: conda install ffmpeg" -ForegroundColor Yellow
    }
} catch {
    Write-Host "⚠ FFmpeg not found in PATH" -ForegroundColor Yellow
    Write-Host "Please install FFmpeg from https://ffmpeg.org/download.html" -ForegroundColor Yellow
    Write-Host "Or use: conda install ffmpeg" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "Setup completed!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor Cyan
Write-Host "1. Download models: bash scripts/download_models.sh" -ForegroundColor White
Write-Host "2. Run SadTalker: python launcher.py" -ForegroundColor White
Write-Host ""
Write-Host "To activate the environment in the future:" -ForegroundColor Cyan
Write-Host ".\sadtalker_env\Scripts\Activate.ps1" -ForegroundColor White
Write-Host ""
Write-Host "Press any key to continue..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown") 