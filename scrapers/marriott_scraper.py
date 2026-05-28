"""
Marriott.com web scraper for detailed hotel information.
Extracts descriptions, amenities, images, and check-in/out times.
"""
import requests
from bs4 import BeautifulSoup
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from config.settings import DEFAULT_HEADERS, RAW_DATA_DIR
from utils.logger import setup_logger
from utils.rate_limiter import rate_limit, retry_on_failure
from utils.validators import sanitize_text

logger = setup_logger(__name__)


class MarriottScraper:
    """Scrapes detailed hotel information from Marriott.com."""
    
    def __init__(self):
        """Initialize Marriott scraper."""
        self.session = requests.Session()
        self.session.headers.update(DEFAULT_HEADERS)
        self.raw_data_dir = RAW_DATA_DIR
        logger.info("Marriott scraper initialized")
    
    @rate_limit(delay=3)  # 3 second delay for Marriott.com
    @retry_on_failure()
    def scrape_hotel_details(self, hotel_name: str, city: str) -> Optional[Dict[str, Any]]:
        """
        Scrape detailed hotel information from Marriott.com.
        
        Args:
            hotel_name: Name of the hotel
            city: City where hotel is located
            
        Returns:
            Dictionary with detailed hotel information or None
        """
        try:
            # Construct search URL (this is a simplified approach)
            # In production, you'd need to handle Marriott's actual search/API
            search_query = f"{hotel_name} {city}".replace(' ', '+')
            search_url = f"https://www.marriott.com/search/default.mi?search={search_query}"
            
            logger.info(f"Scraping Marriott.com for: {hotel_name}")
            
            response = self.session.get(search_url, timeout=30)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Extract hotel details (structure depends on Marriott's HTML)
            # This is a template - actual selectors need to be updated based on current site structure
            hotel_data = {
                'name': hotel_name,
                'city': city,
                'description': self._extract_description(soup),
                'amenities': self._extract_amenities(soup),
                'images': self._extract_images(soup),
                'check_in_time': self._extract_check_in_time(soup),
                'check_out_time': self._extract_check_out_time(soup),
                'category': self._extract_category(soup)
            }
            
            return hotel_data
            
        except requests.RequestException as e:
            logger.error(f"Failed to scrape {hotel_name}: {e}")
            return None
        except Exception as e:
            logger.error(f"Unexpected error scraping {hotel_name}: {e}")
            return None
    
    def _extract_description(self, soup: BeautifulSoup) -> str:
        """
        Extract hotel description from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Hotel description text
        """
        try:
            # Look for common description selectors
            description_selectors = [
                'div.hotel-description',
                'div.property-description',
                'div[class*="description"]',
                'p.overview-text'
            ]
            
            for selector in description_selectors:
                element = soup.select_one(selector)
                if element:
                    return sanitize_text(element.get_text(strip=True))
            
            # Fallback: look for meta description
            meta_desc = soup.find('meta', {'name': 'description'})
            if meta_desc and meta_desc.get('content'):
                return sanitize_text(meta_desc['content'])
            
            return ''
        except Exception as e:
            logger.warning(f"Failed to extract description: {e}")
            return ''
    
    def _extract_amenities(self, soup: BeautifulSoup) -> List[str]:
        """
        Extract hotel amenities from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of amenity names
        """
        try:
            amenities = []
            
            # Look for amenities sections
            amenity_selectors = [
                'ul.amenities-list li',
                'div.amenities-section li',
                'div[class*="amenity"] li',
                'ul[class*="features"] li'
            ]
            
            for selector in amenity_selectors:
                elements = soup.select(selector)
                if elements:
                    amenities.extend([
                        sanitize_text(elem.get_text(strip=True))
                        for elem in elements
                        if elem.get_text(strip=True)
                    ])
                    break
            
            # Remove duplicates and empty strings
            return list(set(filter(None, amenities)))
        except Exception as e:
            logger.warning(f"Failed to extract amenities: {e}")
            return []
    
    def _extract_images(self, soup: BeautifulSoup) -> List[str]:
        """
        Extract hotel image URLs from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of image URLs (minimum 5)
        """
        try:
            images = []
            
            # Look for image galleries
            img_selectors = [
                'div.hotel-gallery img',
                'div.image-gallery img',
                'div[class*="photo"] img',
                'img[class*="hotel-image"]'
            ]
            
            for selector in img_selectors:
                img_elements = soup.select(selector)
                if img_elements:
                    for img in img_elements:
                        src = img.get('src') or img.get('data-src')
                        if src and src.startswith('http'):
                            images.append(src)
                    break
            
            # Ensure we have at least 5 images (or return what we have)
            return images[:10] if images else []  # Limit to 10 images
        except Exception as e:
            logger.warning(f"Failed to extract images: {e}")
            return []
    
    def _extract_check_in_time(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Extract check-in time from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Check-in time string or None
        """
        try:
            # Look for check-in time
            checkin_patterns = [
                'Check-in',
                'Check in',
                'Arrival'
            ]
            
            for pattern in checkin_patterns:
                element = soup.find(text=lambda t: t and pattern in t)
                if element:
                    # Extract time from surrounding text
                    parent = element.find_parent()
                    if parent:
                        text = parent.get_text(strip=True)
                        # Simple extraction - could be improved with regex
                        if 'PM' in text or 'AM' in text:
                            return sanitize_text(text)
            
            return '15:00'  # Default check-in time
        except Exception as e:
            logger.warning(f"Failed to extract check-in time: {e}")
            return '15:00'
    
    def _extract_check_out_time(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Extract check-out time from page.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Check-out time string or None
        """
        try:
            # Look for check-out time
            checkout_patterns = [
                'Check-out',
                'Check out',
                'Departure'
            ]
            
            for pattern in checkout_patterns:
                element = soup.find(text=lambda t: t and pattern in t)
                if element:
                    parent = element.find_parent()
                    if parent:
                        text = parent.get_text(strip=True)
                        if 'PM' in text or 'AM' in text:
                            return sanitize_text(text)
            
            return '11:00'  # Default check-out time
        except Exception as e:
            logger.warning(f"Failed to extract check-out time: {e}")
            return '11:00'
    
    def _extract_category(self, soup: BeautifulSoup) -> str:
        """
        Extract hotel category (luxury, business, etc.).
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Hotel category string
        """
        try:
            # Look for category indicators
            text_content = soup.get_text().lower()
            
            if any(word in text_content for word in ['luxury', 'premium', 'ritz-carlton', 'jw marriott']):
                return 'luxury'
            elif any(word in text_content for word in ['business', 'courtyard', 'executive']):
                return 'business'
            elif any(word in text_content for word in ['resort', 'beach', 'spa']):
                return 'resort'
            else:
                return 'standard'
        except Exception as e:
            logger.warning(f"Failed to extract category: {e}")
            return 'standard'
    
    def save_hotel_details(self, hotel_data: Dict[str, Any], filename: str):
        """
        Save scraped hotel details to JSON file.
        
        Args:
            hotel_data: Hotel data dictionary
            filename: Output filename
        """
        try:
            filepath = self.raw_data_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(hotel_data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved hotel details to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save hotel details: {e}")