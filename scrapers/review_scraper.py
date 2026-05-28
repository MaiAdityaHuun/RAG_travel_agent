"""
Review scraper for extracting hotel reviews.
Collects exactly 5 reviews per hotel from Google Places.
"""
from typing import List, Dict, Any, Optional
from datetime import datetime
from config.settings import MAX_REVIEWS_PER_HOTEL
from utils.logger import setup_logger
from utils.validators import generate_unique_id, sanitize_text

logger = setup_logger(__name__)


class ReviewScraper:
    """Scrapes and processes hotel reviews."""
    
    def __init__(self, google_places_scraper):
        """
        Initialize review scraper.
        
        Args:
            google_places_scraper: Instance of GooglePlacesScraper
        """
        self.google_scraper = google_places_scraper
        logger.info("Review scraper initialized")
    
    def extract_reviews_from_place_details(
        self,
        place_details: Dict[str, Any],
        hotel_id: str,
        max_reviews: int = MAX_REVIEWS_PER_HOTEL
    ) -> List[Dict[str, Any]]:
        """
        Extract reviews from Google Places details.
        
        Args:
            place_details: Google Places API place details result
            hotel_id: Hotel identifier
            max_reviews: Maximum number of reviews to extract
            
        Returns:
            List of review dictionaries
        """
        try:
            reviews_data = []
            raw_reviews = place_details.get('reviews', [])
            
            if not raw_reviews:
                logger.warning(f"No reviews found for hotel {hotel_id}")
                return []
            
            # Take only the specified number of reviews
            for review in raw_reviews[:max_reviews]:
                review_dict = self._process_review(review, hotel_id)
                if review_dict:
                    reviews_data.append(review_dict)
            
            logger.info(f"Extracted {len(reviews_data)} reviews for hotel {hotel_id}")
            return reviews_data
            
        except Exception as e:
            logger.error(f"Failed to extract reviews for hotel {hotel_id}: {e}")
            return []
    
    def _process_review(self, review: Dict[str, Any], hotel_id: str) -> Optional[Dict[str, Any]]:
        """
        Process a single review into standardized format.
        
        Args:
            review: Raw review data from Google Places
            hotel_id: Hotel identifier
            
        Returns:
            Processed review dictionary or None
        """
        try:
            # Generate unique review ID
            review_id = generate_unique_id('review', review.get('time', ''))
            
            # Extract review date
            review_time = review.get('time')
            if review_time:
                review_date = datetime.fromtimestamp(review_time).strftime('%Y-%m-%d')
            else:
                review_date = datetime.now().strftime('%Y-%m-%d')
            
            return {
                'review_id': review_id,
                'hotel_id': hotel_id,
                'rating': review.get('rating'),
                'review_text': sanitize_text(review.get('text', '')),
                'reviewer_name': sanitize_text(review.get('author_name', 'Anonymous')),
                'review_date': review_date,
                'source': 'Google Places'
            }
        except Exception as e:
            logger.error(f"Failed to process review: {e}")
            return None
    
    def get_reviews_for_hotel(self, place_id: str, hotel_id: str) -> List[Dict[str, Any]]:
        """
        Get reviews for a specific hotel using its place_id.
        
        Args:
            place_id: Google Place ID
            hotel_id: Hotel identifier
            
        Returns:
            List of review dictionaries
        """
        try:
            # Get detailed place information including reviews
            place_details = self.google_scraper.get_hotel_details(place_id)
            
            if not place_details:
                logger.warning(f"Could not get place details for {place_id}")
                return []
            
            return self.extract_reviews_from_place_details(place_details, hotel_id)
            
        except Exception as e:
            logger.error(f"Failed to get reviews for place_id {place_id}: {e}")
            return []