@echo off
echo ========================================
echo  Walmart Job Automation - Quick Install
echo ========================================
echo.
echo This script will:
echo 1. Check if Python is installed
echo 2. Install required packages
echo 3. Test the installation
echo.
echo Press any key to continue or Ctrl+C to exit...
pause >nul

echo.
echo Step 1: Checking Python installation...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python is not installed or not in PATH
    echo Please install Python from https://python.org/downloads/
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
) else (
    echo ✅ Python is installed
    python --version
)

echo.
echo Step 2: Installing required packages...
echo This may take a few minutes...
pip install --upgrade pip
pip install -r requirements.txt

if %errorlevel% neq 0 (
    echo ❌ Failed to install packages
    echo Trying individual package installation...
    pip install selenium==4.15.2
    pip install webdriver-manager==4.0.1
    pip install beautifulsoup4==4.12.2
    pip install requests==2.31.0
    pip install pandas==2.1.3
    pip install lxml==4.9.3
    pip install schedule==1.2.0
)

echo.
echo Step 3: Testing installation...
echo.
echo Testing Python packages...
python -c "import selenium; print('✓ Selenium:', selenium.__version__)" 2>nul || echo "❌ Selenium not installed"
python -c "import requests; print('✓ Requests:', requests.__version__)" 2>nul || echo "❌ Requests not installed"
python -c "import pandas; print('✓ Pandas:', pandas.__version__)" 2>nul || echo "❌ Pandas not installed"
python -c "import bs4; print('✓ BeautifulSoup:', bs4.__version__)" 2>nul || echo "❌ BeautifulSoup not installed"

echo.
echo Step 4: Running quick test...
python -c "
try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    print('✅ Basic imports successful')
    
    # Test webdriver manager
    from webdriver_manager.chrome import ChromeDriverManager
    print('✅ WebDriver Manager works')
    
    print('✅ Installation appears to be successful!')
except Exception as e:
    print('❌ Error during test:', str(e))
"

echo.
echo ========================================
echo Installation complete!
echo ========================================
echo.
echo You can now run the scripts using:
echo - run_job_monitor.bat (Windows Batch)
echo - run_job_monitor.ps1 (PowerShell)
echo - Or directly: python script_name.py
echo.
echo Next steps:
echo 1. Make sure Chrome browser is installed
echo 2. Configure Telegram notifications (optional): python setup_config.py
echo 3. Run a test: python walmart_jobs_scraper_super_optimized.py
echo 4. Start monitoring: python fast_job_monitor.py
echo.
pause
