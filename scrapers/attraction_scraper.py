"""
Attraction scraper for finding nearby points of interest.
Searches within 5 KM radius of each hotel.
"""
from typing import List, Dict, Any, Tuple, Optional
from config.settings import ATTRACTION_RADIUS_KM
from utils.logger import setup_logger
from utils.validators import generate_unique_id, sanitize_text
from processors.distance_calculator import calculate_haversine_distance

logger = setup_logger(__name__)


class AttractionScraper:
    """Scrapes nearby attractions for hotels."""
    
    def __init__(self, google_places_scraper):
        """
        Initialize attraction scraper.
        
        Args:
            google_places_scraper: Instance of GooglePlacesScraper
        """
        self.google_scraper = google_places_scraper
        logger.info("Attraction scraper initialized")
    
    def find_attractions_near_hotel(
        self,
        hotel_id: str,
        latitude: float,
        longitude: float
    ) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
        """
        Find attractions near a hotel location.
        
        Args:
            hotel_id: Hotel identifier
            latitude: Hotel latitude
            longitude: Hotel longitude
            
        Returns:
            Tuple of (attractions_list, hotel_attraction_mappings)
        """
        try:
            # Search for nearby attractions
            raw_attractions = self.google_scraper.search_nearby_attractions(
                latitude=latitude,
                longitude=longitude
            )
            
            if not raw_attractions:
                logger.warning(f"No attractions found near hotel {hotel_id}")
                return [], []
            
            attractions = []
            mappings = []
            
            for raw_attr in raw_attractions:
                # Process attraction data
                attraction = self._process_attraction(raw_attr)
                if attraction:
                    attractions.append(attraction)
                    
                    # Calculate distance from hotel
                    distance_km = calculate_haversine_distance(
                        latitude,
                        longitude,
                        attraction['latitude'],
                        attraction['longitude']
                    )
                    
                    # Only include if within radius
                    if distance_km <= ATTRACTION_RADIUS_KM:
                        mapping = {
                            'hotel_id': hotel_id,
                            'attraction_id': attraction['attraction_id'],
                            'distance_km': round(distance_km, 2)
                        }
                        mappings.append(mapping)
            
            logger.info(f"Found {len(attractions)} attractions within {ATTRACTION_RADIUS_KM}km of hotel {hotel_id}")
            return attractions, mappings
            
        except Exception as e:
            logger.error(f"Failed to find attractions for hotel {hotel_id}: {e}")
            return [], []
    
    def _process_attraction(self, raw_attraction: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Process raw attraction data into standardized format.
        
        Args:
            raw_attraction: Raw attraction data from Google Places
            
        Returns:
            Processed attraction dictionary or None
        """
        try:
            place_id = raw_attraction.get('place_id')
            if not place_id:
                return None
            
            # Generate unique attraction ID
            attraction_id = generate_unique_id('attraction', place_id)
            
            # Get photo URL if available
            photo_ref = raw_attraction.get('photo_reference')
            image_url = None
            if photo_ref:
                image_url = self.google_scraper.get_photo_url(photo_ref)
            
            return {
                'attraction_id': attraction_id,
                'name': sanitize_text(raw_attraction.get('name', '')),
                'category': raw_attraction.get('category'),
                'address': sanitize_text(raw_attraction.get('address', '')),
                'latitude': raw_attraction.get('latitude'),
                'longitude': raw_attraction.get('longitude'),
                'rating': raw_attraction.get('rating'),
                'description': '',  # Can be enhanced with place details call
                'image_url': image_url,
                'source': 'Google Places'
            }
        except Exception as e:
            logger.error(f"Failed to process attraction: {e}")
            return None
    
    def get_attraction_details(self, place_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information for a specific attraction.
        
        Args:
            place_id: Google Place ID
            
        Returns:
            Detailed attraction information or None
        """
        try:
            details = self.google_scraper.get_hotel_details(place_id)
            if details:
                return {
                    'description': sanitize_text(details.get('editorial_summary', {}).get('overview', '')),
                    'website': details.get('website'),
                    'phone': details.get('formatted_phone_number'),
                    'opening_hours': details.get('opening_hours', {}).get('weekday_text', [])
                }
            return None
        except Exception as e:
            logger.error(f"Failed to get attraction details for {place_id}: {e}")
            return None