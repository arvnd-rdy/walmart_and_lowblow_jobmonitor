# Walmart Job Automation - Setup Guide

This guide will help you set up the Walmart job automation system on a new laptop.

## Prerequisites

### 1. **Python 3.8 or Higher**
- Download from: https://www.python.org/downloads/
- During installation, make sure to check "Add Python to PATH"
- Verify installation: Open Command Prompt and type `python --version`

### 2. **Google Chrome Browser**
- Download from: https://www.google.com/chrome/
- The automation uses Chrome browser, so it must be installed
- Make sure Chrome is up to date

### 3. **Git (Optional but Recommended)**
- Download from: https://git-scm.com/downloads
- Only needed if you want to clone from a repository

## Installation Steps

### Step 1: Extract Files
1. Extract the zip file to a folder (e.g., `C:\walmart_automation`)
2. Open Command Prompt or PowerShell as Administrator
3. Navigate to the folder: `cd C:\walmart_automation`

### Step 2: Install Python Dependencies
```bash
# Install required packages
pip install -r requirements.txt

# If the above fails, install packages individually:
pip install selenium==4.15.2
pip install webdriver-manager==4.0.1
pip install beautifulsoup4==4.12.2
pip install requests==2.31.0
pip install pandas==2.1.3
pip install lxml==4.9.3
pip install schedule==1.2.0
```

### Step 3: Test Installation
Run a simple test to make sure everything works:
```bash
python walmart_jobs_scraper_super_optimized.py
```

If you see jobs being scraped successfully, you're ready to go!

## Configuration (Optional)

### Telegram Notifications
If you want to receive Telegram notifications:

1. **Create a Telegram Bot:**
   - Open Telegram and search for "@BotFather"
   - Send `/newbot` and follow the instructions
   - Save the Bot Token (looks like: `123456789:ABCdefGHIjklMNOpqrSTUvwxyz`)

2. **Get Your Chat ID:**
   - Send a message to your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Look for your `chat_id` in the response

3. **Update the Configuration:**
   - Copy `config.env.example` to `config.env`
   - Edit `config.env` and add your Telegram bot token and chat ID
   - Or set environment variables: `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`

### Location Settings
To change the job search location:
- Edit the `location_params` in the Python files
- Current setting is for Windsor, ON, Canada

## Running the Scripts

### 1. **Single Job Scrape (Walmart)**
```bash
python walmart_jobs_scraper_super_optimized.py
```
- Scrapes current Walmart jobs once
- Saves results to files

### 2. **Single Job Scrape (Walmart with IDs)**
```bash
python walmart_jobs_scraper_with_ids.py
```
- More detailed scraping with job IDs
- Saves to CSV and JSON

### 3. **Continuous Monitoring**
```bash
python fast_job_monitor.py
```
- Monitors both Walmart and Loblaw every 3 minutes
- Sends notifications for new jobs
- Press Ctrl+C to stop

### 4. **Loblaw Jobs Only**
```bash
python loblaw_jobs_scraper_optimized.py
```
- Scrapes Loblaw jobs only

## Troubleshooting

### Common Issues:

**1. "python is not recognized"**
- Python is not in PATH
- Reinstall Python and check "Add to PATH"
- Or use full path: `C:\Python312\python.exe script.py`

**2. "No module named 'selenium'"**
- Dependencies not installed
- Run: `pip install -r requirements.txt`

**3. "ChromeDriver not found"**
- The script will automatically download ChromeDriver
- Make sure Chrome browser is installed and updated

**4. "Permission denied" errors**
- Run Command Prompt as Administrator
- Check antivirus settings

**5. Network/Connection errors**
- Check internet connection
- Some corporate networks may block automation
- Try running with `headless=False` to see what's happening

### Performance Tips:

1. **For faster execution:**
   - Set `headless=True` in the scripts
   - Close unnecessary programs
   - Use wired internet connection

2. **For debugging:**
   - Set `headless=False` to see the browser
   - Check the generated log files

3. **For continuous monitoring:**
   - Run on a dedicated laptop/computer
   - Ensure stable internet connection
   - Consider using a virtual private server (VPS)

## File Structure

```
walmart_automation/
├── fast_job_monitor.py              # Main monitoring script
├── walmart_jobs_scraper_super_optimized.py  # Walmart scraper
├── walmart_jobs_scraper_with_ids.py # Detailed Walmart scraper
├── loblaw_jobs_scraper_optimized.py # Loblaw scraper
├── requirements.txt                  # Python dependencies
├── SETUP_GUIDE.md                   # This file
└── README.md                        # Project documentation
```

## Support

If you encounter issues:
1. Check the error messages carefully
2. Ensure all prerequisites are installed
3. Try running each script individually to isolate issues
4. Check if Chrome browser opens (when headless=False)

## Security Notes

- Keep your Telegram bot token private
- Don't share credentials in the code
- Be respectful of website rate limits
- Consider using this for personal job searching only

---

**Happy Job Hunting! 🎯**
