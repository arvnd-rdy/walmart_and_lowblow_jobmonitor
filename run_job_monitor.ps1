# Walmart Job Automation Scripts - PowerShell Launcher

function Show-Menu {
    Clear-Host
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "    Walmart Job Automation Scripts" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Choose an option:" -ForegroundColor Yellow
    Write-Host "1. Run Walmart Scraper (Single run)" -ForegroundColor Cyan
    Write-Host "2. Run Walmart Scraper with IDs" -ForegroundColor Cyan
    Write-Host "3. Start Continuous Job Monitor" -ForegroundColor Cyan
    Write-Host "4. Run Loblaw Scraper Only" -ForegroundColor Cyan
    Write-Host "5. Install/Update Dependencies" -ForegroundColor Cyan
    Write-Host "6. Test Installation" -ForegroundColor Cyan
    Write-Host "7. Exit" -ForegroundColor Red
    Write-Host ""
}

function Install-Dependencies {
    Write-Host "Installing/Updating Dependencies..." -ForegroundColor Yellow
    Write-Host ""
    
    try {
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        Write-Host ""
        Write-Host "Dependencies installation complete!" -ForegroundColor Green
    }
    catch {
        Write-Host "Error installing dependencies: $_" -ForegroundColor Red
    }
    
    Write-Host ""
    Write-Host "Press any key to continue..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}

function Test-Installation {
    Write-Host "Testing Installation..." -ForegroundColor Yellow
    Write-Host ""
    
    try {
        Write-Host "Python version:" -ForegroundColor Cyan
        python --version
        Write-Host ""
        
        Write-Host "Checking required packages..." -ForegroundColor Cyan
        python -c "import selenium; print(f'✓ Selenium: {selenium.__version__}')"
        python -c "import requests; print(f'✓ Requests: {requests.__version__}')"
        python -c "import pandas; print(f'✓ Pandas: {pandas.__version__}')"
        python -c "import bs4; print(f'✓ BeautifulSoup: {bs4.__version__}')"
        python -c "import webdriver_manager; print(f'✓ WebDriver Manager: {webdriver_manager.__version__}')"
        
        Write-Host ""
        Write-Host "✅ Installation test complete!" -ForegroundColor Green
    }
    catch {
        Write-Host "❌ Error testing installation: $_" -ForegroundColor Red
    }
    
    Write-Host ""
    Write-Host "Press any key to continue..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}

function Run-Script {
    param([string]$ScriptName, [string]$Description)
    
    Write-Host ""
    Write-Host "Running $Description..." -ForegroundColor Yellow
    Write-Host ""
    
    try {
        python $ScriptName
    }
    catch {
        Write-Host "Error running script: $_" -ForegroundColor Red
    }
    
    Write-Host ""
    Write-Host "Press any key to continue..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}

function Start-Monitor {
    Write-Host ""
    Write-Host "Starting Continuous Job Monitor..." -ForegroundColor Yellow
    Write-Host "Press Ctrl+C to stop monitoring" -ForegroundColor Red
    Write-Host ""
    
    try {
        python fast_job_monitor.py
    }
    catch {
        Write-Host "Error running monitor: $_" -ForegroundColor Red
    }
    
    Write-Host ""
    Write-Host "Press any key to continue..."
    $null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
}

# Main loop
do {
    Show-Menu
    $choice = Read-Host "Enter your choice (1-7)"
    
    switch ($choice) {
        "1" { Run-Script "walmart_jobs_scraper_super_optimized.py" "Walmart Scraper (Single run)" }
        "2" { Run-Script "walmart_jobs_scraper_with_ids.py" "Walmart Scraper with IDs" }
        "3" { Start-Monitor }
        "4" { Run-Script "loblaw_jobs_scraper_optimized.py" "Loblaw Scraper" }
        "5" { Install-Dependencies }
        "6" { Test-Installation }
        "7" { 
            Write-Host ""
            Write-Host "Goodbye!" -ForegroundColor Green
            break
        }
        default { 
            Write-Host "Invalid choice. Please try again." -ForegroundColor Red
            Start-Sleep -Seconds 2
        }
    }
} while ($choice -ne "7")
