#!/usr/bin/env python3
"""
Super Optimized Walmart Jobs Scraper - Designed for slow loading pages
Handles timeout issues, connection problems, and slow DOM elements
"""

import time
import json
import os
import glob
import re
from datetime import datetime
from typing import List, Dict, Optional
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException, WebDriverException
from webdriver_manager.chrome import ChromeDriverManager


class SuperOptimizedWalmartJobsScraper:
    def __init__(self, headless: bool = True):
        """
        Initialize the super optimized scraper
        
        Args:
            headless (bool): Run browser in headless mode (default: True for speed)
        """
        self.base_url = "https://walmart.wd5.myworkdayjobs.com/WalmartExternal"
        self.location_params = "?locationCountry=a30a87ed25634629aa6c3958aa2b91ea&primaryLocation=e7c28d4d303d0101b1afdd1b98d40000"
        self.jobs = []
        self.driver = None
        self.headless = headless
        
        # Performance settings
        self.page_load_timeout = 90  # Extended timeout for slow pages
        self.element_wait_timeout = 60  # Extended wait for elements
        self.retry_delay = 10  # Delay between retries
        self.max_retries = 3
        
    def setup_driver(self):
        """Setup Chrome WebDriver with maximum optimization for slow pages"""
        chrome_options = Options()
        
        if self.headless:
            chrome_options.add_argument("--headless=new")  # New headless mode
        
        # Essential performance arguments
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        chrome_options.add_argument("--window-size=1280,720")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Speed optimizations
        chrome_options.add_argument("--disable-images")
        chrome_options.add_argument("--disable-plugins")
        chrome_options.add_argument("--disable-extensions")
        chrome_options.add_argument("--disable-background-timer-throttling")
        chrome_options.add_argument("--disable-renderer-backgrounding")
        chrome_options.add_argument("--disable-backgrounding-occluded-windows")
        chrome_options.add_argument("--disable-client-side-phishing-detection")
        chrome_options.add_argument("--disable-sync")
        chrome_options.add_argument("--disable-default-apps")
        chrome_options.add_argument("--no-first-run")
        chrome_options.add_argument("--no-default-browser-check")
        chrome_options.add_argument("--disable-background-networking")
        chrome_options.add_argument("--disable-features=TranslateUI")
        chrome_options.add_argument("--memory-pressure-off")
        chrome_options.add_argument("--disable-ipc-flooding-protection")
        chrome_options.add_argument("--disable-hang-monitor")
        chrome_options.add_argument("--disable-prompt-on-repost")
        chrome_options.add_argument("--disable-domain-reliability")
        chrome_options.add_argument("--disable-component-update")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--aggressive-cache-discard")
        
        # Disable logging and audio
        chrome_options.add_argument("--log-level=3")
        chrome_options.add_argument("--silent")
        chrome_options.add_argument("--disable-audio-output")
        chrome_options.add_argument("--disable-crash-reporter")
        
        # Performance preferences
        prefs = {
            "profile.default_content_setting_values": {
                "notifications": 2,
                "media_stream_mic": 2,
                "media_stream_camera": 2,
                "geolocation": 2,
                "plugins": 2,
                "automatic_downloads": 2,
            },
            "profile.default_content_settings": {
                "popups": 0,
                "multiple-automatic-downloads": 2,
            },
            "profile.managed_default_content_settings": {
                "images": 2,  # Block images
            },
        }
        chrome_options.add_experimental_option("prefs", prefs)
        
        # Try to initialize WebDriver
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Set timeouts
            self.driver.set_page_load_timeout(self.page_load_timeout)
            self.driver.implicitly_wait(10)
            
            print("✓ Super optimized Chrome WebDriver initialized")
            
        except Exception as e:
            print(f"⚠️  Error with webdriver-manager approach: {e}")
            try:
                self.driver = webdriver.Chrome(options=chrome_options)
                print("✓ Chrome WebDriver initialized with automatic detection")
            except Exception as e2:
                print(f"❌ Error with automatic ChromeDriver detection: {e2}")
                raise e2
    
    def safe_wait_for_element(self, selector: str, timeout: int = None) -> bool:
        """Safely wait for an element with retries"""
        if timeout is None:
            timeout = self.element_wait_timeout
            
        for attempt in range(self.max_retries):
            try:
                WebDriverWait(self.driver, timeout).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                print(f"✓ Found element: {selector}")
                return True
            except TimeoutException:
                print(f"⏰ Timeout waiting for {selector} (attempt {attempt + 1})")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return False
            except Exception as e:
                print(f"❌ Error waiting for element {selector}: {e}")
                return False
        return False
    
    def wait_for_page_ready(self, timeout: int = None) -> bool:
        """Wait for page to be ready with extended timeout"""
        if timeout is None:
            timeout = self.page_load_timeout
            
        for attempt in range(self.max_retries):
            try:
                # Wait for document ready state
                WebDriverWait(self.driver, timeout).until(
                    lambda driver: driver.execute_script("return document.readyState") == "complete"
                )
                
                # Additional wait for dynamic content
                time.sleep(5)
                
                print("✓ Page is ready")
                return True
                
            except TimeoutException:
                print(f"⏰ Page load timeout (attempt {attempt + 1})")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return False
            except Exception as e:
                print(f"❌ Error waiting for page ready: {e}")
                return False
        return False
    
    def find_job_elements(self):
        """Find job elements with multiple fallback strategies"""
        print("🔍 Searching for job elements...")
        
        # Strategy 1: Wait for specific job selectors
        job_selectors = [
            "li.css-1q2dra3",  # Primary job card selector
            "div[data-automation-id='jobPostingListItem']",
            "a[href*='job']",
            "[data-automation-id*='job']",
            ".job-card",
            ".search-result-item"
        ]
        
        for selector in job_selectors:
            if self.safe_wait_for_element(selector, timeout=30):
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                if elements:
                    print(f"✓ Found {len(elements)} elements with selector: {selector}")
                    return elements
        
        # Strategy 2: Wait longer and try again
        print("🔄 Trying extended wait strategy...")
        time.sleep(15)  # Extra wait for very slow pages
        
        for selector in job_selectors:
            elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f"✓ Found {len(elements)} elements with selector: {selector}")
                return elements
        
        print("❌ No job elements found")
        return []
    
    def extract_job_id_from_text(self, text: str) -> str:
        """Extract job ID from text content"""
        if not text:
            return ""
        
        # Look for patterns like R-1234567
        patterns = [
            r'\b([A-Z]-\d+)\b',  # R-1234567
            r'\b(R\d+)\b',       # R1234567
            r'\b([A-Z]{2}-\d+)\b',  # WM-1234567
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return ""
    
    def extract_job_info(self, element) -> Dict:
        """Extract job information from element with robust error handling"""
        try:
            # Get all text content
            full_text = element.text.strip()
            
            # Extract job ID
            job_id = self.extract_job_id_from_text(full_text)
            
            # Extract title
            title = ""
            title_selectors = [
                "a[data-automation-id='jobTitle']",
                "h3 a",
                "h1", "h2", "h3", "h4",
                "strong", "b"
            ]
            
            for selector in title_selectors:
                try:
                    title_elem = element.find_element(By.CSS_SELECTOR, selector)
                    title = title_elem.text.strip()
                    if title and len(title) > 3:
                        break
                except:
                    continue
            
            # If no title found, extract from first line
            if not title and full_text:
                lines = full_text.split('\n')
                for line in lines:
                    line = line.strip()
                    if line and len(line) > 3 and len(line) < 100:
                        title = line
                        break
            
            # Extract location
            location = ""
            location_selectors = [
                "[data-automation-id='locations'] dd",
                "[data-automation-id='locations']",
                ".job-location",
                ".location"
            ]
            
            for selector in location_selectors:
                try:
                    location_elem = element.find_element(By.CSS_SELECTOR, selector)
                    location = location_elem.text.strip()
                    if location:
                        break
                except:
                    continue
            
            # Extract location from text if not found
            if not location and full_text:
                location_patterns = [
                    r'([A-Z][a-z]+,\s*[A-Z]{2})',  # City, State
                    r'([A-Z][a-z]+\s*[A-Z]{2})',   # City State
                ]
                
                for pattern in location_patterns:
                    match = re.search(pattern, full_text)
                    if match:
                        location = match.group(1)
                        break
            
            # Extract link
            link = ""
            try:
                link_elem = element.find_element(By.CSS_SELECTOR, "a[data-automation-id='jobTitle']")
                link = link_elem.get_attribute("href")
            except:
                try:
                    link_elem = element.find_element(By.CSS_SELECTOR, "a[href*='job']")
                    link = link_elem.get_attribute("href")
                except:
                    pass
            
            return {
                "title": title,
                "location": location,
                "link": link,
                "job_id": job_id,
                "scraped_at": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ Error extracting job info: {e}")
            return {
                "title": "",
                "location": "",
                "link": "",
                "job_id": "",
                "scraped_at": datetime.now().isoformat()
            }
    
    def scrape_jobs_with_ids(self, max_pages: int = 1) -> List[Dict]:
        """Scrape jobs with super optimization for slow pages"""
        if not self.driver:
            self.setup_driver()
        
        try:
            # Navigate to jobs page
            full_url = f"{self.base_url}{self.location_params}"
            print(f"🌐 Navigating to: {full_url}")
            
            self.driver.get(full_url)
            
            # Wait for page to be ready
            if not self.wait_for_page_ready():
                print("❌ Page failed to load properly")
                return []
            
            # Find job elements
            job_elements = self.find_job_elements()
            
            if not job_elements:
                print("❌ No job elements found")
                return []
            
            print(f"📋 Processing {len(job_elements)} job elements...")
            
            # Extract job information
            for i, element in enumerate(job_elements):
                try:
                    job_info = self.extract_job_info(element)
                    
                    if job_info["title"] and job_info["title"] != "":
                        # Check for duplicates
                        is_duplicate = False
                        if job_info["job_id"]:
                            is_duplicate = any(job["job_id"] == job_info["job_id"] for job in self.jobs)
                        else:
                            is_duplicate = any(
                                job["title"] == job_info["title"] and 
                                job["location"] == job_info["location"] 
                                for job in self.jobs
                            )
                        
                        if not is_duplicate:
                            self.jobs.append(job_info)
                            print(f"✓ Added: {job_info['title']} (ID: {job_info['job_id']})")
                        else:
                            print(f"⚠ Skipped duplicate: {job_info['title']}")
                    
                except Exception as e:
                    print(f"❌ Error processing job {i+1}: {e}")
                    continue
            
            print(f"✅ Successfully scraped {len(self.jobs)} jobs")
            
        except Exception as e:
            print(f"❌ Error during scraping: {e}")
        
        return self.jobs
    
    def cleanup(self):
        """Clean up WebDriver resources"""
        if self.driver:
            try:
                self.driver.quit()
                print("✓ WebDriver cleaned up")
            except Exception as e:
                print(f"⚠️  Error during cleanup: {e}")


def main():
    """Test the super optimized scraper"""
    print("🚀 Starting Super Optimized Walmart Jobs Scraper...")
    
    scraper = SuperOptimizedWalmartJobsScraper(headless=True)
    
    try:
        jobs = scraper.scrape_jobs_with_ids(max_pages=1)
        
        if jobs:
            print(f"\n✅ Found {len(jobs)} jobs:")
            for i, job in enumerate(jobs, 1):
                print(f"{i}. {job['title']} - {job['location']} (ID: {job['job_id']})")
        else:
            print("❌ No jobs found")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        scraper.cleanup()


if __name__ == "__main__":
    main()
