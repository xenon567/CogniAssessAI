# Start Frontend Server
# This script starts the Next.js development server

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Starting CogniAssess AI Frontend" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if in frontend directory
if (!(Test-Path "package.json")) {
    Write-Host "✗ Please run this script from the frontend directory" -ForegroundColor Red
    Write-Host "  cd frontend" -ForegroundColor Yellow
    Write-Host "  .\start-frontend.ps1" -ForegroundColor Yellow
    exit 1
}

# Check if node_modules exists
if (!(Test-Path "node_modules")) {
    Write-Host "✗ Dependencies not installed. Run setup.ps1 first" -ForegroundColor Red
    exit 1
}

# Check if .env.local exists
if (!(Test-Path ".env.local")) {
    Write-Host "✗ .env.local file not found. Run setup.ps1 first" -ForegroundColor Red
    exit 1
}

Write-Host "Starting Next.js development server..." -ForegroundColor Yellow
Write-Host "Application will be available at: http://localhost:3000" -ForegroundColor Cyan
Write-Host ""
Write-Host "Press Ctrl+C to stop the server" -ForegroundColor Gray
Write-Host ""

npm run dev
