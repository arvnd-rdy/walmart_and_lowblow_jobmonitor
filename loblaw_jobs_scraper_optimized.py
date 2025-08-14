import requests
from bs4 import BeautifulSoup
import time
import logging
import re
from typing import List, Dict, Optional
from urllib.parse import urljoin, urlparse

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class LoblawJobsScraper:
    def __init__(self):
        self.base_url = "https://careers.loblaw.ca"
        self.search_url = "https://careers.loblaw.ca/jobs"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'no-cache',
        })
        
        # Configuration
        self.max_retries = 3
        self.timeout = 30
        self.retry_delay = 2

    def scrape_jobs(self, location="Windsor%2C%20ON%2C%20Canada", employment_type="Part%20Time") -> List[Dict]:
        """
        Scrape jobs from Loblaw careers website with retry logic
        
        Args:
            location: URL encoded location (default: Windsor, ON)
            employment_type: URL encoded employment type (default: Part Time)
            
        Returns:
            List of job dictionaries
        """
        for attempt in range(self.max_retries):
            try:
                return self._scrape_jobs_internal(location, employment_type)
            except requests.RequestException as e:
                logger.warning(f"Request error on attempt {attempt + 1}/{self.max_retries}: {e}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))  # Exponential backoff
                else:
                    logger.error(f"Failed to scrape Loblaw jobs after {self.max_retries} attempts")
                    return []
            except Exception as e:
                logger.error(f"Unexpected error while scraping Loblaw: {e}")
                return []

    def _scrape_jobs_internal(self, location: str, employment_type: str) -> List[Dict]:
        """Internal method to scrape jobs"""
        # Construct the search URL with filters
        url = f"{self.search_url}?location_name={location}&location_type=2&filter%5Bemployment_type%5D%5B0%5D={employment_type}"
        
        logger.info(f"Scraping Loblaw jobs from: {url}")
        
        response = self.session.get(url, timeout=self.timeout)
        response.raise_for_status()
        
        # Check if response is valid
        if not response.content:
            logger.error("Empty response from Loblaw website")
            return []
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find all job cards
        job_cards = soup.find_all('li', class_='results-list__item')
        
        if not job_cards:
            logger.warning("No job cards found on Loblaw page")
            return []
        
        logger.info(f"Found {len(job_cards)} job cards")
        
        jobs = []
        for i, card in enumerate(job_cards, 1):
            try:
                job = self._extract_job_info(card)
                if job:
                    jobs.append(job)
                    logger.debug(f"Extracted job {i}/{len(job_cards)}: {job.get('title', 'Unknown')}")
                else:
                    logger.warning(f"Failed to extract job info from card {i}")
            except Exception as e:
                logger.error(f"Error extracting job info from card {i}: {e}")
                continue
        
        logger.info(f"Successfully scraped {len(jobs)} jobs from Loblaw")
        return jobs

    def _extract_job_info(self, card) -> Optional[Dict]:
        """
        Extract job information from a job card element
        
        Args:
            card: BeautifulSoup element representing a job card
            
        Returns:
            Dictionary with job information or None if extraction fails
        """
        try:
            # Extract job title and link
            title_element = card.find('h3', class_='results-list__item-title')
            if not title_element:
                logger.debug("No title element found")
                return None
                
            title_link = title_element.find('a', class_='results-list__item-title--link')
            if not title_link:
                logger.debug("No title link found")
                return None
                
            job_title = title_link.get_text(strip=True)
            if not job_title:
                logger.debug("Empty job title")
                return None
                
            job_url = title_link.get('href', '')
            
            # Make URL absolute if it's relative
            if job_url:
                job_url = urljoin(self.base_url, job_url)
            
            # Extract distance
            distance_element = card.find('span', class_='results-list__item-distance--label')
            distance = distance_element.get_text(strip=True) if distance_element else "N/A"
            
            # Extract location/street
            street_element = card.find('span', class_='results-list__item-street--label')
            location = street_element.get_text(strip=True) if street_element else "N/A"
            
            # Extract brand/store name
            brand_element = card.find('span', class_='results-list__item-brand--label')
            brand = brand_element.get_text(strip=True) if brand_element else "N/A"
            
            # Create unique identifier using title + location + brand
            job_id = self._create_job_id(job_title, location, brand)
            
            job_info = {
                'id': job_id,
                'title': job_title,
                'location': location,
                'distance': distance,
                'brand': brand,
                'url': job_url,
                'company': 'Loblaw',
                'scraped_at': time.time()
            }
            
            return job_info
            
        except Exception as e:
            logger.error(f"Error extracting job info: {e}")
            return None

    def _create_job_id(self, title: str, location: str, brand: str) -> str:
        """
        Create a unique job ID from title, location, and brand
        
        Args:
            title: Job title
            location: Job location
            brand: Store brand
            
        Returns:
            Unique job ID string
        """
        # Clean and combine the fields
        combined = f"{title}_{location}_{brand}"
        
        # Remove special characters and normalize
        cleaned = re.sub(r'[^\w\s-]', '', combined)
        cleaned = re.sub(r'\s+', '_', cleaned)
        cleaned = cleaned.replace('-', '_')
        
        # Limit length to avoid extremely long IDs
        if len(cleaned) > 200:
            cleaned = cleaned[:200]
        
        return cleaned

    def get_job_ids(self, location="Windsor%2C%20ON%2C%20Canada", employment_type="Part%20Time") -> List[str]:
        """
        Get list of job IDs from Loblaw
        
        Args:
            location: URL encoded location
            employment_type: URL encoded employment type
            
        Returns:
            List of job IDs
        """
        jobs = self.scrape_jobs(location, employment_type)
        return [job['id'] for job in jobs if job.get('id')]

    def validate_url(self, url: str) -> bool:
        """
        Validate if a URL is properly formatted
        
        Args:
            url: URL to validate
            
        Returns:
            True if URL is valid, False otherwise
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

def main():
    """Test the optimized scraper"""
    scraper = LoblawJobsScraper()
    
    print("=== Loblaw Jobs Scraper Test (Optimized) ===")
    jobs = scraper.scrape_jobs()
    
    if jobs:
        print(f"\nFound {len(jobs)} jobs:")
        for i, job in enumerate(jobs, 1):
            print(f"\n{i}. {job['title']}")
            print(f"   Location: {job['location']}")
            print(f"   Distance: {job['distance']}")
            print(f"   Brand: {job['brand']}")
            print(f"   ID: {job['id']}")
            print(f"   URL: {job['url']}")
            
            # Validate URL
            if scraper.validate_url(job['url']):
                print(f"   ✓ Valid URL")
            else:
                print(f"   ⚠ Invalid URL")
    else:
        print("No jobs found or error occurred")

if __name__ == "__main__":
    main() 