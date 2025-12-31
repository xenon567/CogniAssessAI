# CogniAssess AI - Automated Setup Script
# This script sets up both frontend and backend

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  CogniAssess AI - Setup Script" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check prerequisites
Write-Host "Checking prerequisites..." -ForegroundColor Yellow

# Check Node.js
try {
    $nodeVersion = node --version
    Write-Host "[OK] Node.js found: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Node.js not found. Please install Node.js 18+ from https://nodejs.org" -ForegroundColor Red
    exit 1
}

# Check Python
try {
    $pythonVersion = python --version
    Write-Host "[OK] Python found: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] Python not found. Please install Python 3.10+ from https://python.org" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setting up Frontend" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Setup Frontend
Set-Location frontend

if (Test-Path "node_modules") {
    Write-Host "Node modules already exist. Skipping npm install..." -ForegroundColor Yellow
} else {
    Write-Host "Installing frontend dependencies..." -ForegroundColor Yellow
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[ERROR] Frontend installation failed" -ForegroundColor Red
        Set-Location ..
        exit 1
    }
    Write-Host "[OK] Frontend dependencies installed" -ForegroundColor Green
}

# Create .env.local if it doesn't exist
if (!(Test-Path ".env.local")) {
    Write-Host "Creating .env.local..." -ForegroundColor Yellow
    Copy-Item .env.example .env.local
    Write-Host "[OK] Created .env.local" -ForegroundColor Green
    Write-Host ""
    Write-Host "[WARNING] IMPORTANT: Edit frontend/.env.local and add your OpenAI API key!" -ForegroundColor Yellow
    Write-Host ""
} else {
    Write-Host "[OK] .env.local already exists" -ForegroundColor Green
}

Set-Location ..

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setting up Backend" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Setup Backend
Set-Location backend

# Create virtual environment
if (Test-Path "venv") {
    Write-Host "Virtual environment already exists. Skipping creation..." -ForegroundColor Yellow
} else {
    Write-Host "Creating Python virtual environment..." -ForegroundColor Yellow
    python -m venv venv
    Write-Host "[OK] Virtual environment created" -ForegroundColor Green
}

# Install dependencies using the virtual environment's pip directly
Write-Host "Installing backend dependencies..." -ForegroundColor Yellow
Write-Host "(This may take a few minutes...)" -ForegroundColor Gray

& .\venv\Scripts\python.exe -m pip install --upgrade pip
& .\venv\Scripts\pip.exe install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host "[ERROR] Backend installation failed" -ForegroundColor Red
    Set-Location ..
    exit 1
}
Write-Host "[OK] Backend dependencies installed" -ForegroundColor Green

# Create .env if it doesn't exist
if (!(Test-Path ".env")) {
    Write-Host "Creating .env..." -ForegroundColor Yellow
    Copy-Item .env.example .env
    Write-Host "[OK] Created .env" -ForegroundColor Green
    Write-Host ""
    Write-Host "[WARNING] IMPORTANT: Edit backend/.env and add your OpenAI API key!" -ForegroundColor Yellow
    Write-Host ""
} else {
    Write-Host "[OK] .env already exists" -ForegroundColor Green
}

# Create uploads directory
if (!(Test-Path "uploads")) {
    New-Item -ItemType Directory -Path "uploads" | Out-Null
    New-Item -ItemType Directory -Path "uploads/audio" | Out-Null
    New-Item -ItemType Directory -Path "uploads/video" | Out-Null
    Write-Host "[OK] Created uploads directory" -ForegroundColor Green
}

Set-Location ..

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Setup Complete!" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Next steps:" -ForegroundColor Yellow
Write-Host ""
Write-Host "1. Add your OpenAI API key to:" -ForegroundColor White
Write-Host "   - frontend/.env.local" -ForegroundColor Gray
Write-Host "   - backend/.env" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start the backend (in one terminal):" -ForegroundColor White
Write-Host "   cd backend" -ForegroundColor Gray
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "   python app/main.py" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start the frontend (in another terminal):" -ForegroundColor White
Write-Host "   cd frontend" -ForegroundColor Gray
Write-Host "   npm run dev" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Open http://localhost:3000 in your browser" -ForegroundColor White
Write-Host ""
Write-Host "For more details, see QUICKSTART.md" -ForegroundColor Cyan
Write-Host ""
