"""
Google Places API integration for Marriott Hotel AgenticAI System.
Handles hotel discovery and nearby attraction searches.
"""
import googlemaps
import json
from typing import List, Dict, Any, Optional
from pathlib import Path
from config.settings import (
    GOOGLE_PLACES_API_KEY,
    MARRIOTT_BRANDS,
    ATTRACTION_CATEGORIES,
    ATTRACTION_RADIUS_METERS,
    RAW_DATA_DIR
)
from utils.logger import setup_logger
from utils.rate_limiter import rate_limit, retry_on_failure
from utils.validators import generate_unique_id

logger = setup_logger(__name__)


class GooglePlacesScraper:
    """Scrapes hotel and attraction data from Google Places API."""
    
    def __init__(self):
        """Initialize Google Places API client."""
        self.client = googlemaps.Client(key=GOOGLE_PLACES_API_KEY)
        self.raw_data_dir = RAW_DATA_DIR
        self.raw_data_dir.mkdir(parents=True, exist_ok=True)
        logger.info("Google Places API client initialized")
    
    @rate_limit()
    @retry_on_failure()
    def search_hotels_in_city(self, city: str, state: str) -> List[Dict[str, Any]]:
        """
        Search for Marriott hotels in a specific city.
        
        Args:
            city: City name
            state: State name
            
        Returns:
            List of hotel dictionaries with basic information
        """
        hotels = []
        
        for brand in MARRIOTT_BRANDS:
            query = f"{brand} hotel in {city}, {state}, India"
            logger.info(f"Searching: {query}")
            
            try:
                # Text search for hotels
                results = self.client.places(
                    query=query,
                    type='lodging',
                    region='in'  # India
                )
                
                if results.get('results'):
                    for place in results['results']:
                        hotel_data = self._extract_hotel_basic_info(place, brand, city, state)
                        if hotel_data:
                            hotels.append(hotel_data)
                            logger.debug(f"Found hotel: {hotel_data['name']}")
                
                # Handle pagination if available
                while results.get('next_page_token'):
                    import time
                    time.sleep(2)  # Required delay for next_page_token
                    
                    results = self.client.places(
                        page_token=results['next_page_token']
                    )
                    
                    if results.get('results'):
                        for place in results['results']:
                            hotel_data = self._extract_hotel_basic_info(place, brand, city, state)
                            if hotel_data:
                                hotels.append(hotel_data)
                
            except Exception as e:
                logger.error(f"Failed to search hotels for {query}: {e}")
                continue
        
        logger.info(f"Found {len(hotels)} hotels in {city}, {state}")
        return hotels
    
    def _extract_hotel_basic_info(
        self,
        place: Dict[str, Any],
        brand: str,
        city: str,
        state: str
    ) -> Optional[Dict[str, Any]]:
        """
        Extract basic hotel information from Google Places result.
        
        Args:
            place: Google Places API result
            brand: Marriott brand name
            city: City name
            state: State name
            
        Returns:
            Dictionary with hotel basic info or None if invalid
        """
        try:
            place_id = place.get('place_id')
            if not place_id:
                return None
            
            location = place.get('geometry', {}).get('location', {})
            
            return {
                'place_id': place_id,
                'name': place.get('name'),
                'brand': brand,
                'address': place.get('formatted_address'),
                'city': city,
                'state': state,
                'country': 'India',
                'latitude': location.get('lat'),
                'longitude': location.get('lng'),
                'rating': place.get('rating'),
                'user_ratings_total': place.get('user_ratings_total', 0),
                'types': place.get('types', []),
                'business_status': place.get('business_status')
            }
        except Exception as e:
            logger.error(f"Failed to extract hotel info: {e}")
            return None
    
    @rate_limit()
    @retry_on_failure()
    def get_hotel_details(self, place_id: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information for a specific hotel.
        
        Args:
            place_id: Google Place ID
            
        Returns:
            Dictionary with detailed hotel information
        """
        try:
            result = self.client.place(
                place_id=place_id,
                fields=[
    'name',
    'formatted_address',
    'formatted_phone_number',
    'international_phone_number',
    'website',
    'url',
    'rating',
    'user_ratings_total',
    'reviews',
    'editorial_summary',
    'opening_hours',
    'current_opening_hours',
    'geometry',
    'business_status',
    'price_level',
    'type',
    'photo',
    'address_component',
    'wheelchair_accessible_entrance',
    'reservable',
    'serves_breakfast',
    'serves_lunch',
    'serves_dinner',
    'serves_brunch',
    'takeout',
    'delivery',
    'dine_in',
    'curbside_pickup',
    'plus_code'
]
            )
            
            if result.get('status') == 'OK':
                details = result.get('result', {})

                editorial_summary = (
                    details.get('editorial_summary', {})
                    .get('overview', '')
                )

                details['hotel_description'] = editorial_summary

                return details
            else:
                logger.warning(f"Failed to get details for place_id {place_id}: {result.get('status')}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to get hotel details for {place_id}: {e}")
            return None
    
    @rate_limit()
    @retry_on_failure()
    def search_nearby_attractions(
        self,
        latitude: float,
        longitude: float,
        radius: int = ATTRACTION_RADIUS_METERS
    ) -> List[Dict[str, Any]]:
        """
        Search for attractions near a hotel location.
        
        Args:
            latitude: Hotel latitude
            longitude: Hotel longitude
            radius: Search radius in meters (default 5000m = 5km)
            
        Returns:
            List of attraction dictionaries
        """
        attractions = []
        
        for category in ATTRACTION_CATEGORIES:
            try:
                results = self.client.places_nearby(
                    location=(latitude, longitude),
                    radius=radius,
                    type=category
                )
                
                if results.get('results'):
                    for place in results['results']:
                        attraction_data = self._extract_attraction_info(place, category)
                        if attraction_data:
                            attractions.append(attraction_data)
                
                # # Handle pagination
                # while results.get('next_page_token'):
                #     import time
                #     time.sleep(2)
                    
                #     results = self.client.places_nearby(
                #         page_token=results['next_page_token']
                #     )
                    
                #     if results.get('results'):
                #         for place in results['results']:
                #             attraction_data = self._extract_attraction_info(place, category)
                #             if attraction_data:
                #                 attractions.append(attraction_data)
                
            except Exception as e:
                logger.error(f"Failed to search attractions for category {category}: {e}")
                continue
        
        # Remove duplicates based on place_id
        unique_attractions = {attr['place_id']: attr for attr in attractions}.values()
        logger.info(f"Found {len(unique_attractions)} unique attractions within {radius}m")
        
        return list(unique_attractions)
    
    def _extract_attraction_info(
        self,
        place: Dict[str, Any],
        category: str
    ) -> Optional[Dict[str, Any]]:
        """
        Extract attraction information from Google Places result.
        
        Args:
            place: Google Places API result
            category: Attraction category
            
        Returns:
            Dictionary with attraction info or None if invalid
        """
        try:
            place_id = place.get('place_id')
            if not place_id:
                return None
            
            location = place.get('geometry', {}).get('location', {})
            
            # Get photo reference if available
            photos = place.get('photos', [])
            photo_reference = photos[0].get('photo_reference') if photos else None
            
            return {
                'place_id': place_id,
                'name': place.get('name'),
                'category': category,
                'address': place.get('vicinity'),
                'latitude': location.get('lat'),
                'longitude': location.get('lng'),
                'rating': place.get('rating'),
                'user_ratings_total': place.get('user_ratings_total', 0),
                'types': place.get('types', []),
                'photo_reference': photo_reference,
                'business_status': place.get('business_status')
            }
        except Exception as e:
            logger.error(f"Failed to extract attraction info: {e}")
            return None
    
    def get_photo_url(self, photo_reference: str, max_width: int = 400) -> Optional[str]:
        """
        Get photo URL from photo reference.
        
        Args:
            photo_reference: Google Places photo reference
            max_width: Maximum width of the photo
            
        Returns:
            Photo URL or None
        """
        if not photo_reference:
            return None
        
        try:
            # Construct photo URL
            return f"https://maps.googleapis.com/maps/api/place/photo?maxwidth={max_width}&photoreference={photo_reference}&key={GOOGLE_PLACES_API_KEY}"
        except Exception as e:
            logger.error(f"Failed to generate photo URL: {e}")
            return None
    
    def extract_amenities(self, details: Dict[str, Any]) -> List[str]:
        """
        Extract hotel amenities from Google Place details.
        """

        amenities = []

        amenity_mappings = {
            'serves_breakfast': 'breakfast',
            'serves_lunch': 'lunch',
            'serves_dinner': 'dinner',
            'serves_brunch': 'brunch',
            'delivery': 'delivery',
            'takeout': 'takeout',
            'dine_in': 'dine_in',
            'reservable': 'reservable',
            'wheelchair_accessible_entrance': 'wheelchair_accessible',
        }

        for field, amenity_name in amenity_mappings.items():
            if details.get(field):
                amenities.append(amenity_name)

        return amenities

    def save_raw_data(self, data: List[Dict[str, Any]], filename: str):
        """
        Save raw scraped data to JSON file.
        
        Args:
            data: List of data dictionaries
            filename: Output filename
        """
        try:
            filepath = self.raw_data_dir / filename
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved {len(data)} records to {filepath}")
        except Exception as e:
            logger.error(f"Failed to save raw data to {filename}: {e}")
    
    def discover_hotels_across_india(self, cities: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Discover Marriott hotels across multiple cities in India.
        
        Args:
            cities: List of dictionaries with 'city' and 'state' keys
            
        Returns:
            List of all discovered hotels
        """
        all_hotels = []
        
        for location in cities:
            city = location['city']
            state = location['state']
            
            logger.info(f"Discovering hotels in {city}, {state}")
            hotels = self.search_hotels_in_city(city, state)
            all_hotels.extend(hotels)
        
        # Remove duplicates based on place_id
        unique_hotels = {hotel['place_id']: hotel for hotel in all_hotels}.values()
        unique_hotels_list = list(unique_hotels)
        
        # Save raw data
        self.save_raw_data(unique_hotels_list, 'discovered_hotels.json')
        
        logger.info(f"Total unique hotels discovered: {len(unique_hotels_list)}")
        return unique_hotels_list