# CogniAssess AI - Verification Script
# This script checks if your setup is complete and ready to run

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  CogniAssess AI - Setup Verification" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

$allGood = $true

# Check Node.js
Write-Host "Checking Node.js..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "  ✓ Node.js: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Node.js not found" -ForegroundColor Red
    $allGood = $false
}

# Check Python
Write-Host "Checking Python..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version
    Write-Host "  ✓ Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  ✗ Python not found" -ForegroundColor Red
    $allGood = $false
}

Write-Host ""
Write-Host "Checking Frontend Setup..." -ForegroundColor Yellow

# Check frontend directory
if (!(Test-Path "frontend")) {
    Write-Host "  ✗ frontend/ directory not found" -ForegroundColor Red
    $allGood = $false
} else {
    Write-Host "  ✓ frontend/ directory exists" -ForegroundColor Green
    
    # Check node_modules
    if (!(Test-Path "frontend/node_modules")) {
        Write-Host "  ✗ node_modules not found (run: cd frontend && npm install)" -ForegroundColor Red
        $allGood = $false
    } else {
        Write-Host "  ✓ Dependencies installed" -ForegroundColor Green
    }
    
    # Check .env.local
    if (!(Test-Path "frontend/.env.local")) {
        Write-Host "  ✗ .env.local not found (copy from .env.example)" -ForegroundColor Red
        $allGood = $false
    } else {
        Write-Host "  ✓ .env.local exists" -ForegroundColor Green
        
        # Check if OpenAI key is configured
        $envContent = Get-Content "frontend/.env.local" -Raw
        if ($envContent -match "your_openai_api_key_here" -or $envContent -notmatch "NEXT_PUBLIC_OPENAI_API_KEY=sk-") {
            Write-Host "  ⚠️  OpenAI API key not configured in .env.local" -ForegroundColor Yellow
        } else {
            Write-Host "  ✓ OpenAI API key configured" -ForegroundColor Green
        }
    }
    
    # Check key files
    $frontendFiles = @(
        "frontend/package.json",
        "frontend/tsconfig.json",
        "frontend/next.config.js",
        "frontend/tailwind.config.ts",
        "frontend/src/app/page.tsx",
        "frontend/src/app/layout.tsx",
        "frontend/src/app/assessment/page.tsx",
        "frontend/src/app/results/page.tsx"
    )
    
    $missingFiles = 0
    foreach ($file in $frontendFiles) {
        if (!(Test-Path $file)) {
            $missingFiles++
        }
    }
    
    if ($missingFiles -gt 0) {
        Write-Host "  ✗ $missingFiles core files missing" -ForegroundColor Red
        $allGood = $false
    } else {
        Write-Host "  ✓ All core files present" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "Checking Backend Setup..." -ForegroundColor Yellow

# Check backend directory
if (!(Test-Path "backend")) {
    Write-Host "  ✗ backend/ directory not found" -ForegroundColor Red
    $allGood = $false
} else {
    Write-Host "  ✓ backend/ directory exists" -ForegroundColor Green
    
    # Check virtual environment
    if (!(Test-Path "backend/venv")) {
        Write-Host "  ✗ Virtual environment not found (run: cd backend && python -m venv venv)" -ForegroundColor Red
        $allGood = $false
    } else {
        Write-Host "  ✓ Virtual environment exists" -ForegroundColor Green
    }
    
    # Check .env
    if (!(Test-Path "backend/.env")) {
        Write-Host "  ✗ .env not found (copy from .env.example)" -ForegroundColor Red
        $allGood = $false
    } else {
        Write-Host "  ✓ .env exists" -ForegroundColor Green
        
        # Check if OpenAI key is configured
        $envContent = Get-Content "backend/.env" -Raw
        if ($envContent -match "your_openai_api_key_here" -or $envContent -notmatch "OPENAI_API_KEY=sk-") {
            Write-Host "  ⚠️  OpenAI API key not configured in .env" -ForegroundColor Yellow
        } else {
            Write-Host "  ✓ OpenAI API key configured" -ForegroundColor Green
        }
    }
    
    # Check key files
    $backendFiles = @(
        "backend/requirements.txt",
        "backend/app/main.py",
        "backend/app/services/audio_analyzer.py",
        "backend/app/services/video_analyzer.py",
        "backend/app/services/text_analyzer.py",
        "backend/app/services/scoring_engine.py"
    )
    
    $missingFiles = 0
    foreach ($file in $backendFiles) {
        if (!(Test-Path $file)) {
            $missingFiles++
        }
    }
    
    if ($missingFiles -gt 0) {
        Write-Host "  ✗ $missingFiles core files missing" -ForegroundColor Red
        $allGood = $false
    } else {
        Write-Host "  ✓ All core files present" -ForegroundColor Green
    }
    
    # Check uploads directory
    if (!(Test-Path "backend/uploads")) {
        Write-Host "  ⚠️  uploads/ directory will be created on first run" -ForegroundColor Yellow
    } else {
        Write-Host "  ✓ uploads/ directory exists" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "Checking Documentation..." -ForegroundColor Yellow

$docFiles = @(
    "README.md",
    "QUICKSTART.md",
    "DEPLOYMENT.md",
    "TROUBLESHOOTING.md",
    "ARCHITECTURE.md",
    "PROJECT_SUMMARY.md",
    "DOCUMENTATION_INDEX.md"
)

$missingDocs = 0
foreach ($file in $docFiles) {
    if (!(Test-Path $file)) {
        $missingDocs++
    }
}

if ($missingDocs -gt 0) {
    Write-Host "  ✗ $missingDocs documentation files missing" -ForegroundColor Red
} else {
    Write-Host "  ✓ All documentation present" -ForegroundColor Green
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan

if ($allGood) {
    Write-Host "  ✅ Setup verification PASSED!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Your CogniAssess AI system is ready!" -ForegroundColor Green
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Make sure OpenAI API keys are configured" -ForegroundColor White
    Write-Host "2. Start the backend:" -ForegroundColor White
    Write-Host "   cd backend" -ForegroundColor Gray
    Write-Host "   .\start-backend.ps1" -ForegroundColor Gray
    Write-Host ""
    Write-Host "3. Start the frontend (in new terminal):" -ForegroundColor White
    Write-Host "   cd frontend" -ForegroundColor Gray
    Write-Host "   .\start-frontend.ps1" -ForegroundColor Gray
    Write-Host ""
    Write-Host "4. Open http://localhost:3000 in your browser" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host "  ⚠️  Setup verification FAILED!" -ForegroundColor Red
    Write-Host "========================================" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Please address the issues above." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Quick fixes:" -ForegroundColor Yellow
    Write-Host "- Run .\setup.ps1 to complete setup" -ForegroundColor White
    Write-Host "- Ensure Node.js 18+ and Python 3.10+ are installed" -ForegroundColor White
    Write-Host "- Copy .env.example files and add your OpenAI API key" -ForegroundColor White
    Write-Host ""
    Write-Host "For detailed help, see QUICKSTART.md" -ForegroundColor Cyan
    Write-Host ""
}

Write-Host "========================================" -ForegroundColor Cyan
