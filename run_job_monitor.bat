@echo off
echo ========================================
echo    Walmart Job Automation Scripts
echo ========================================
echo.
echo Choose an option:
echo 1. Run Walmart Scraper (Single run)
echo 2. Run Walmart Scraper with IDs
echo 3. Start Continuous Job Monitor
echo 4. Run Loblaw Scraper Only
echo 5. Install/Update Dependencies
echo 6. Test Installation
echo 7. Exit
echo.

set /p choice=Enter your choice (1-7): 

if "%choice%"=="1" goto walmart_single
if "%choice%"=="2" goto walmart_ids
if "%choice%"=="3" goto monitor
if "%choice%"=="4" goto loblaw
if "%choice%"=="5" goto install_deps
if "%choice%"=="6" goto test_install
if "%choice%"=="7" goto exit

echo Invalid choice. Please try again.
pause
goto :start

:walmart_single
echo.
echo Running Walmart Scraper (Single run)...
echo.
python walmart_jobs_scraper_super_optimized.py
pause
goto :start

:walmart_ids
echo.
echo Running Walmart Scraper with IDs...
echo.
python walmart_jobs_scraper_with_ids.py
pause
goto :start

:monitor
echo.
echo Starting Continuous Job Monitor...
echo Press Ctrl+C to stop monitoring
echo.
python fast_job_monitor.py
pause
goto :start

:loblaw
echo.
echo Running Loblaw Scraper...
echo.
python loblaw_jobs_scraper_optimized.py
pause
goto :start

:install_deps
echo.
echo Installing/Updating Dependencies...
echo.
pip install -r requirements.txt
echo.
echo Dependencies installation complete!
pause
goto :start

:test_install
echo.
echo Testing Installation...
echo.
echo Python version:
python --version
echo.
echo Checking required packages...
python -c "import selenium; print(f'Selenium: {selenium.__version__}')"
python -c "import requests; print(f'Requests: {requests.__version__}')"
python -c "import pandas; print(f'Pandas: {pandas.__version__}')"
python -c "import bs4; print(f'BeautifulSoup: {bs4.__version__}')"
echo.
echo Installation test complete!
pause
goto :start

:exit
echo.
echo Goodbye!
pause
exit

:start
cls
goto :eof
