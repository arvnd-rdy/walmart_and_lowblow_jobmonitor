#!/usr/bin/env python3
"""
Fast Job Monitor - Optimized for 3-minute checks with immediate notifications
Checks Walmart and Loblaw every 3 minutes and sends instant notifications for new jobs
"""

import time
import json
import requests
import os
import gc
from datetime import datetime
from typing import List, Dict, Set
from concurrent.futures import ThreadPoolExecutor, as_completed
import socket
from urllib3.exceptions import NewConnectionError, MaxRetryError
from requests.exceptions import ConnectionError, Timeout, RequestException

# Import scrapers
from walmart_jobs_scraper_super_optimized import SuperOptimizedWalmartJobsScraper
from loblaw_jobs_scraper_optimized import LoblawJobsScraper

def load_config():
    """Load configuration from config.env or .env file if it exists"""
    config = {}
    
    # Try config.env first, then .env
    config_files = ["config.env", ".env"]
    
    for config_file in config_files:
        if os.path.exists(config_file):
            try:
                with open(config_file, "r") as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith("#") and "=" in line:
                            key, value = line.split("=", 1)
                            config[key.strip()] = value.strip()
                print(f"✅ Configuration loaded from {config_file}")
                break  # Use the first file found
            except Exception as e:
                print(f"⚠️  Warning: Could not load {config_file}: {e}")
                continue
    
    return config

class FastJobMonitor:
    def __init__(self):
        """Initialize the fast job monitor"""
        # Load configuration
        config = load_config()
        
        # Telegram settings - Load from config file, environment, or use defaults
        self.telegram_bot_token = (config.get("TELEGRAM_BOT_TOKEN") or 
                                 os.getenv("TELEGRAM_BOT_TOKEN", "your_bot_token_here"))
        self.telegram_chat_id = (config.get("TELEGRAM_CHAT_ID") or 
                               os.getenv("TELEGRAM_CHAT_ID", "your_chat_id_here"))
        
        # Check if Telegram is properly configured
        if self.telegram_bot_token == "your_bot_token_here" or self.telegram_chat_id == "your_chat_id_here":
            print("⚠️  Warning: Telegram credentials not configured!")
            print("   Create config.env or .env file with your credentials (see config.env.example)")
            print("   Or set TELEGRAM_BOT_TOKEN and TELEGRAM_CHAT_ID environment variables")
        
        # Timing settings
        self.check_interval = int(config.get("CHECK_INTERVAL", os.getenv("CHECK_INTERVAL", "180")))
        self.telegram_timeout = 3  # Fast timeout for quick notifications
        
        # File paths
        self.walmart_ids_file = "walmart_jobs.json"
        self.loblaw_ids_file = "loblaw_jobs.json"
        
        # Scrapers
        self.walmart_scraper = None
        self.loblaw_scraper = LoblawJobsScraper()
        
        # Performance tracking
        self.scraper_reuse_count = 0
        self.max_scraper_reuse = 5
        self.consecutive_errors = 0
        self.max_consecutive_errors = 3
        
        # HTTP session for better performance
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Connection': 'keep-alive'
        })
        
        # Thread pool for parallel processing
        self.thread_pool = ThreadPoolExecutor(max_workers=2)
        
        print("🚀 Fast Job Monitor initialized")
        print(f"⏰ Will check every {self.check_interval} seconds (3 minutes)")
        if self.telegram_bot_token != "your_bot_token_here":
            print("📱 Telegram notifications enabled")
        else:
            print("📱 Telegram notifications disabled (not configured)")
        print("🔄 Parallel processing enabled")
    
    def send_instant_notification(self, message: str) -> bool:
        """Send instant notification to Telegram"""
        # Check if Telegram is configured
        if (self.telegram_bot_token == "your_bot_token_here" or 
            self.telegram_chat_id == "your_chat_id_here"):
            print("⚠️  Telegram not configured - skipping notification")
            return False
            
        try:
            url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            data = {
                "chat_id": self.telegram_chat_id,
                "text": message,
                "parse_mode": "HTML"
            }
            
            response = self.session.post(url, data=data, timeout=self.telegram_timeout)
            response.raise_for_status()
            
            print(f"✅ Notification sent instantly!")
            return True
            
        except Exception as e:
            print(f"❌ Failed to send notification: {e}")
            return False
    
    def load_walmart_ids(self) -> Set[str]:
        """Load known Walmart job IDs"""
        try:
            if os.path.exists(self.walmart_ids_file):
                with open(self.walmart_ids_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('job_ids', []))
            return set()
        except:
            return set()
    
    def save_walmart_ids(self, job_ids: Set[str]):
        """Save Walmart job IDs"""
        try:
            data = {
                "job_ids": list(job_ids),
                "last_updated": datetime.now().isoformat(),
                "count": len(job_ids)
            }
            with open(self.walmart_ids_file, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"⚠️ Error saving Walmart IDs: {e}")
    
    def load_loblaw_ids(self) -> Set[str]:
        """Load known Loblaw job IDs"""
        try:
            if os.path.exists(self.loblaw_ids_file):
                with open(self.loblaw_ids_file, 'r') as f:
                    data = json.load(f)
                    return set(data.get('job_ids', []))
            return set()
        except:
            return set()
    
    def save_loblaw_ids(self, job_ids: Set[str]):
        """Save Loblaw job IDs"""
        try:
            data = {
                "job_ids": list(job_ids),
                "last_updated": datetime.now().isoformat(),
                "count": len(job_ids)
            }
            with open(self.loblaw_ids_file, 'w') as f:
                json.dump(data, f)
        except Exception as e:
            print(f"⚠️ Error saving Loblaw IDs: {e}")
    
    def check_walmart_jobs_with_retry(self, max_retries: int = 3) -> List[Dict]:
        """Check Walmart for new jobs with connection error handling"""
        for attempt in range(max_retries):
            try:
                print(f"🔍 Checking Walmart... (attempt {attempt + 1}/{max_retries})")
                
                # Reuse scraper when possible
                if self.walmart_scraper is None or self.scraper_reuse_count >= self.max_scraper_reuse:
                    if self.walmart_scraper:
                        try:
                            self.walmart_scraper.driver.quit()
                        except:
                            pass
                    self.walmart_scraper = SuperOptimizedWalmartJobsScraper(headless=True)
                    self.scraper_reuse_count = 0
                    print("🆕 New Walmart scraper created")
                else:
                    print(f"♻️ Reusing scraper (count: {self.scraper_reuse_count})")
                
                # Get current jobs
                current_jobs = self.walmart_scraper.scrape_jobs_with_ids(max_pages=1)
                self.scraper_reuse_count += 1
                
                if not current_jobs:
                    print("⚠️ No Walmart jobs found")
                    return []
                
                # Find new jobs
                current_ids = {job.get('job_id') for job in current_jobs if job.get('job_id')}
                previous_ids = self.load_walmart_ids()
                new_ids = current_ids - previous_ids
                
                print(f"📊 Walmart: {len(current_ids)} current, {len(new_ids)} new")
                
                if new_ids:
                    new_jobs = [job for job in current_jobs if job.get('job_id') in new_ids]
                    self.save_walmart_ids(current_ids)
                    return new_jobs
                else:
                    self.save_walmart_ids(current_ids)
                    return []
                    
            except (ConnectionError, NewConnectionError, MaxRetryError, socket.error) as e:
                print(f"🔌 Connection error on attempt {attempt + 1}: {str(e)[:100]}...")
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 30  # 30, 60, 90 seconds
                    print(f"⏳ Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)
                    # Force new scraper on connection issues
                    if self.walmart_scraper:
                        try:
                            self.walmart_scraper.driver.quit()
                        except:
                            pass
                    self.walmart_scraper = None
                    self.scraper_reuse_count = 0
                    continue
                else:
                    print("🚨 All connection attempts failed for Walmart")
                    self.consecutive_errors += 1
                    return []
                    
            except Timeout as e:
                print(f"⏰ Timeout error on attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 20  # 20, 40, 60 seconds
                    print(f"⏳ Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)
                    continue
                else:
                    print("🚨 All timeout attempts failed for Walmart")
                    self.consecutive_errors += 1
                    return []
                    
            except Exception as e:
                error_msg = str(e)
                if "WinError 10061" in error_msg or "Connection refused" in error_msg:
                    print(f"🔌 Connection refused on attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 45  # 45, 90, 135 seconds
                        print(f"⏳ Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        # Force new scraper on connection issues
                        if self.walmart_scraper:
                            try:
                                self.walmart_scraper.driver.quit()
                            except:
                                pass
                        self.walmart_scraper = None
                        self.scraper_reuse_count = 0
                        continue
                    else:
                        print("🚨 All connection attempts failed for Walmart")
                        self.consecutive_errors += 1
                        return []
                else:
                    print(f"❌ Unexpected error checking Walmart: {e}")
                    self.consecutive_errors += 1
                    return []
        
        return []
    
    def check_walmart_jobs(self) -> List[Dict]:
        """Check Walmart for new jobs (wrapper with retry logic)"""
        return self.check_walmart_jobs_with_retry()
    
    def check_loblaw_jobs_with_retry(self, max_retries: int = 3) -> List[Dict]:
        """Check Loblaw for new jobs with connection error handling"""
        for attempt in range(max_retries):
            try:
                print(f"🔍 Checking Loblaw... (attempt {attempt + 1}/{max_retries})")
                
                current_jobs = self.loblaw_scraper.scrape_jobs()
                if not current_jobs:
                    print("⚠️ No Loblaw jobs found")
                    return []
                
                # Find new jobs
                current_ids = {job.get('id') for job in current_jobs if job.get('id')}
                previous_ids = self.load_loblaw_ids()
                new_ids = current_ids - previous_ids
                
                print(f"📊 Loblaw: {len(current_ids)} current, {len(new_ids)} new")
                
                if new_ids:
                    new_jobs = [job for job in current_jobs if job.get('id') in new_ids]
                    self.save_loblaw_ids(current_ids)
                    return new_jobs
                else:
                    self.save_loblaw_ids(current_ids)
                    return []
                    
            except (ConnectionError, NewConnectionError, MaxRetryError, socket.error) as e:
                print(f"🔌 Loblaw connection error on attempt {attempt + 1}: {str(e)[:100]}...")
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 20  # 20, 40, 60 seconds
                    print(f"⏳ Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)
                    continue
                else:
                    print("🚨 All connection attempts failed for Loblaw")
                    self.consecutive_errors += 1
                    return []
                    
            except Timeout as e:
                print(f"⏰ Loblaw timeout error on attempt {attempt + 1}: {e}")
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 15  # 15, 30, 45 seconds
                    print(f"⏳ Waiting {wait_time} seconds before retry...")
                    time.sleep(wait_time)
                    continue
                else:
                    print("🚨 All timeout attempts failed for Loblaw")
                    self.consecutive_errors += 1
                    return []
                    
            except Exception as e:
                error_msg = str(e)
                if "WinError 10061" in error_msg or "Connection refused" in error_msg:
                    print(f"🔌 Loblaw connection refused on attempt {attempt + 1}")
                    if attempt < max_retries - 1:
                        wait_time = (attempt + 1) * 30  # 30, 60, 90 seconds
                        print(f"⏳ Waiting {wait_time} seconds before retry...")
                        time.sleep(wait_time)
                        continue
                    else:
                        print("🚨 All connection attempts failed for Loblaw")
                        self.consecutive_errors += 1
                        return []
                else:
                    print(f"❌ Unexpected error checking Loblaw: {e}")
                    self.consecutive_errors += 1
                    return []
        
        return []
    
    def check_loblaw_jobs(self) -> List[Dict]:
        """Check Loblaw for new jobs (wrapper with retry logic)"""
        return self.check_loblaw_jobs_with_retry()
    
    def format_job_message(self, job: Dict, company: str) -> str:
        """Format job for notification"""
        current_time = datetime.now().strftime('%H:%M:%S')
        
        if company == "Walmart":
            return f"""🆕 <b>NEW WALMART JOB!</b>

📋 <b>Position:</b> {job.get('title', 'N/A')}
📍 <b>Location:</b> {job.get('location', 'N/A')}
🆔 <b>Job ID:</b> {job.get('job_id', 'N/A')}
🔗 <b>Apply Now:</b> <a href="{job.get('link', '')}">Click Here</a>

⏰ Found at {current_time}"""
        
        else:  # Loblaw
            return f"""🆕 <b>NEW LOBLAW JOB!</b>

📋 <b>Position:</b> {job.get('title', 'N/A')}
📍 <b>Location:</b> {job.get('location', 'N/A')}
🏪 <b>Store:</b> {job.get('brand', 'N/A')}
📏 <b>Distance:</b> {job.get('distance', 'N/A')}
🔗 <b>Apply Now:</b> <a href="{job.get('url', '')}">Click Here</a>

⏰ Found at {current_time}"""
    
    def run_fast_check(self):
        """Run one fast check cycle"""
        print(f"\n{'='*60}")
        print(f"🔄 FAST CHECK - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        all_new_jobs = []
        
        # Run both checks in parallel for maximum speed
        futures = {
            self.thread_pool.submit(self.check_walmart_jobs): "Walmart",
            self.thread_pool.submit(self.check_loblaw_jobs): "Loblaw"
        }
        
        # Collect results as they complete
        for future in as_completed(futures):
            company = futures[future]
            try:
                new_jobs = future.result()
                all_new_jobs.extend([(job, company) for job in new_jobs])
            except Exception as e:
                print(f"❌ Error in {company} check: {e}")
        
        # Send notifications immediately
        if all_new_jobs:
            print(f"\n🚨 FOUND {len(all_new_jobs)} NEW JOBS! Sending notifications...")
            
            for job, company in all_new_jobs:
                message = self.format_job_message(job, company)
                self.send_instant_notification(message)
                time.sleep(0.2)  # Brief pause between notifications
            
            print(f"✅ Sent {len(all_new_jobs)} notifications!")
            
            # Reset error counter on success
            self.consecutive_errors = 0
        else:
            print("✅ No new jobs found")
        
        # Memory cleanup every few cycles
        if self.scraper_reuse_count % 10 == 0:
            print("🧹 Quick memory cleanup...")
            gc.collect()
        
        print(f"{'='*60}")
    
    def run(self):
        """Main monitoring loop"""
        print(f"\n🚀 STARTING FAST JOB MONITOR")
        print(f"⏰ Checking every {self.check_interval} seconds (3 minutes)")
        print(f"🎯 Monitoring: Walmart + Loblaw")
        print(f"📱 Instant notifications to Telegram")
        print(f"🔄 Parallel processing enabled")
        
        # Send startup notification
        startup_msg = f"""🤖 <b>Fast Job Monitor Started!</b>

✅ Monitoring Walmart + Loblaw
⏰ Checking every 3 minutes
📱 Instant notifications enabled
🚀 Started at {datetime.now().strftime('%H:%M:%S')}

You'll get notifications as soon as new jobs are found!"""
        
        self.send_instant_notification(startup_msg)
        
        try:
            while True:
                try:
                    self.run_fast_check()
                    
                    # Check for too many errors
                    if self.consecutive_errors >= self.max_consecutive_errors:
                        print(f"❌ Too many errors ({self.consecutive_errors}). Stopping.")
                        break
                    
                    # Wait for next check
                    print(f"⏳ Waiting {self.check_interval} seconds until next check...")
                    time.sleep(self.check_interval)
                    
                except KeyboardInterrupt:
                    print("\n🛑 Monitoring stopped by user")
                    break
                except Exception as e:
                    self.consecutive_errors += 1
                    print(f"❌ Unexpected error: {e}")
                    
                    if self.consecutive_errors >= self.max_consecutive_errors:
                        print("❌ Too many consecutive errors. Stopping.")
                        break
                    
                    print("⏳ Waiting 1 minute before retrying...")
                    time.sleep(60)
                    
        finally:
            # Cleanup
            if self.walmart_scraper:
                try:
                    self.walmart_scraper.driver.quit()
                except:
                    pass
            
            self.thread_pool.shutdown(wait=True)
            print("🧹 Cleanup completed")
            
            # Send shutdown notification
            shutdown_msg = f"""🛑 <b>Fast Job Monitor Stopped</b>

Stopped at {datetime.now().strftime('%H:%M:%S')}
Total errors: {self.consecutive_errors}"""
            
            self.send_instant_notification(shutdown_msg)

def main():
    """Main function"""
    monitor = FastJobMonitor()
    monitor.run()

if __name__ == "__main__":
    main()
