# Multi-Site Job Monitor

A Python monitoring system that automatically checks for new job postings from multiple career websites and sends Telegram notifications.

## Features

- **Multi-Site Monitoring**: Monitors both Walmart and Loblaw career websites
- **Real-Time Notifications**: Sends Telegram notifications for new job postings
- **Smart Duplicate Detection**: 
  - Walmart: Uses permanent job ID tracking
  - Loblaw: Uses current state comparison (handles reposted jobs)
- **Automated Scheduling**: Checks for new jobs every 5 minutes
- **Error Handling**: Robust error handling with retries and logging
- **Configurable**: Easy to customize monitoring intervals and notification settings

## Supported Websites

1. **Walmart Careers** - https://walmart.wd5.myworkdayjobs.com/
2. **Loblaw Careers** - https://careers.loblaw.ca/

## Prerequisites

- Python 3.7 or higher
- Google Chrome browser installed
- Telegram bot token and chat ID
- Internet connection

## Installation

1. **Clone or download this repository**

2. **Install required dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up Telegram Bot:**
   - Create a bot using [@BotFather](https://t.me/botfather) on Telegram
   - Get your bot token
   - Get your chat ID (send a message to your bot and check: https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates)

4. **Configure the monitor:**
   - Copy `config.env.example` to `config.env`
   - Edit `config.env` and add your Telegram bot token and chat ID
   - Or set environment variables: `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`

## Usage

### Start Monitoring

Run the multi-site monitor:
```bash
python multi_job_monitor.py
```

The monitor will:
- Check Walmart jobs every 5 minutes
- Check Loblaw jobs every 5 minutes
- Send Telegram notifications for new jobs
- Log all activities to `job_monitor.log`

### Individual Scrapers

You can also run individual scrapers for testing:

**Walmart Scraper:**
```bash
python walmart_jobs_scraper_with_ids.py
```

**Loblaw Scraper:**
```bash
python loblaw_jobs_scraper.py
```

## Configuration

### Monitoring Settings

Edit these variables in `config.env`:

```bash
# Check interval (in seconds)
CHECK_INTERVAL=300

# Telegram settings
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id
```

### Job Search Filters

**Walmart:** Edit location parameters in `walmart_jobs_scraper_with_ids.py`

**Loblaw:** Edit location and employment type in `loblaw_jobs_scraper.py`:
```python
# Default: Windsor, ON, Part Time
location="Windsor%2C%20ON%2C%20Canada"
employment_type="Part%20Time"
```

## File Structure

```
walmart_automation/
├── fast_job_monitor.py          # Main monitoring script
├── walmart_jobs_scraper_super_optimized.py  # Walmart scraper
├── loblaw_jobs_scraper_optimized.py        # Loblaw scraper
├── setup_config.py              # Configuration setup script
├── config.env.example           # Configuration template
├── requirements.txt              # Python dependencies
├── quick_install.bat            # Automated installation
├── run_job_monitor.bat          # Easy script launcher
├── run_job_monitor.ps1          # PowerShell launcher
├── README.md                     # This file
├── SETUP_GUIDE.md               # Detailed setup guide
├── walmart_jobs.json            # Walmart job ID tracking
├── loblaw_jobs.json             # Loblaw current state
└── job_monitor.log              # Monitoring logs
```

## How It Works

### Walmart Monitoring
- Uses permanent job ID tracking
- Stores all seen job IDs in `known_job_ids.txt`
- Only notifies for genuinely new job IDs

### Loblaw Monitoring
- Uses current state comparison
- Stores current job state in `current_loblaw_jobs.txt`
- Overwrites previous state each time
- Catches reposted jobs (handles job deletion/reposting)

### Notification Format

**Walmart Jobs:**
```
🆕 New Walmart Job Found!

📋 Title: [Job Title]
🏢 Company: Walmart
📍 Location: [Location]
🆔 Job ID: [Job ID]
🔗 Apply: [Click Here]
```

**Loblaw Jobs:**
```
🆕 New Loblaw Job Found!

📋 Title: [Job Title]
🏢 Company: Loblaw
📍 Location: [Location]
🏪 Brand: [Store Brand]
📏 Distance: [Distance]
🔗 Apply: [Click Here]
```

## Troubleshooting

### Common Issues

1. **Telegram Bot Not Working**
   - Verify your bot token and chat ID
   - Make sure you've sent a message to your bot first
   - Check if the bot is blocked

2. **ChromeDriver Issues**
   - The script uses `webdriver-manager` to auto-download ChromeDriver
   - Make sure Google Chrome is installed

3. **No Jobs Found**
   - Check your internet connection
   - Verify the target URLs are still valid
   - Check the log file for errors

4. **Permission Errors**
   - Make sure you have write permissions in the directory
   - Close any open files before running

### Log Files

Check `job_monitor.log` for detailed information about:
- Monitoring cycles
- New jobs found
- Errors and warnings
- Telegram notification status

## Legal Notice

This script is for educational purposes only. Please ensure you comply with:
- Website Terms of Service
- robots.txt files
- Applicable laws and regulations
- Rate limiting to avoid overwhelming servers

## Contributing

Feel free to submit issues and enhancement requests!

## License

This project is open source and available under the MIT License. 