# """
# Data normalizer for Marriott Hotel AgenticAI System.
# Cleans, validates, and structures scraped data for database insertion.
# """
# import json
# from typing import Dict, Any, List, Optional
# from pathlib import Path
# from datetime import datetime
# from config.settings import RAW_DATA_DIR, PROCESSED_DATA_DIR
# from utils.logger import setup_logger
# from utils.validators import (
#     validate_hotel_data,
#     validate_attraction_data,
#     sanitize_text,
#     generate_unique_id,
#     validate_coordinates
# )

# logger = setup_logger(__name__)


# class DataNormalizer:
#     """Normalizes and validates scraped data before database insertion."""
    
#     def __init__(self):
#         """Initialize data normalizer."""
#         self.raw_data_dir = RAW_DATA_DIR
#         self.processed_data_dir = PROCESSED_DATA_DIR
#         self.processed_data_dir.mkdir(parents=True, exist_ok=True)
#         logger.info("Data normalizer initialized")
    
#     def normalize_hotel_data(
#         self,
#         raw_hotel: Dict[str, Any],
#         detailed_info: Optional[Dict[str, Any]] = None
#     ) -> Optional[Dict[str, Any]]:
#         """
#         Normalize hotel data from Google Places and Marriott scraper.
        
#         Args:
#             raw_hotel: Raw hotel data from Google Places
#             detailed_info: Additional details from Marriott scraper
            
#         Returns:
#             Normalized hotel dictionary or None if invalid
#         """
#         try:
#             # Generate unique hotel ID
#             place_id = raw_hotel.get('place_id')
#             hotel_id = generate_unique_id('hotel', place_id)
            
#             # Extract and validate coordinates
#             latitude = raw_hotel.get('latitude')
#             longitude = raw_hotel.get('longitude')
            
#             if not validate_coordinates(latitude, longitude):
#                 logger.warning(f"Invalid coordinates for hotel: {raw_hotel.get('name')}")
#                 return None
            
#             # Build normalized hotel data
#             normalized = {
#                 'hotel_id': hotel_id,
#                 'name': sanitize_text(raw_hotel.get('name', '')),
#                 'brand': raw_hotel.get('brand'),
#                 'address': sanitize_text(raw_hotel.get('address', '')),
#                 'city': raw_hotel.get('city'),
#                 'state': raw_hotel.get('state'),
#                 'country': raw_hotel.get('country', 'India'),
#                 'postal_code': self._extract_postal_code(raw_hotel.get('address', '')),
#                 'latitude': float(latitude),
#                 'longitude': float(longitude),
#                 'star_rating': self._normalize_rating(raw_hotel.get('rating')),
#                 'category': None,
#                 'phone': None,
#                 'email': None,
#                 'website': None,
#                 'description': '',
#                 'check_in_time': '15:00',
#                 'check_out_time': '11:00'
#             }
            
#             # Merge detailed information if available
#             if detailed_info:
#                 normalized.update({
#                     'description': sanitize_text(detailed_info.get('description', '')),
#                     'category': detailed_info.get('category'),
#                     'check_in_time': detailed_info.get('check_in_time', '15:00'),
#                     'check_out_time': detailed_info.get('check_out_time', '11:00')
#                 })
            
#             # Validate final data
#             if not validate_hotel_data(normalized):
#                 logger.warning(f"Hotel data validation failed: {normalized.get('name')}")
#                 return None
            
#             logger.debug(f"Normalized hotel: {normalized['name']}")
#             return normalized
            
#         except Exception as e:
#             logger.error(f"Failed to normalize hotel data: {e}")
#             return None

#     def generate_review_summary(self, reviews: List[Dict]) -> str:
#         """
#         Generate summarized review text.
#         """

#         if not reviews:
#             return ""

#         combined_text = " ".join([
#             review.get('review_text', '')
#             for review in reviews
#         ])

#         combined_text = combined_text[:3000]

#         return combined_text
    
#     def normalize_amenities(
#         self,
#         amenities_list: List[str],
#         hotel_id: str
#     ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
#         """
#         Normalize amenities data.
        
#         Args:
#             amenities_list: List of amenity names
#             hotel_id: Hotel identifier
            
#         Returns:
#             Tuple of (amenities, hotel_amenity_links)
#         """
#         amenities = []
#         links = []
        
#         for amenity_name in amenities_list:
#             if not amenity_name or not amenity_name.strip():
#                 continue
            
#             # Clean amenity name
#             clean_name = sanitize_text(amenity_name)
            
#             # Generate amenity ID from name
#             amenity_id = generate_unique_id('amenity', clean_name.lower().replace(' ', '_'))
            
#             # Create amenity record
#             amenity = {
#                 'amenity_id': amenity_id,
#                 'name': clean_name,
#                 'category': self._categorize_amenity(clean_name),
#                 'icon_url': None
#             }
#             amenities.append(amenity)
            
#             # Create hotel-amenity link
#             link = {
#                 'hotel_id': hotel_id,
#                 'amenity_id': amenity_id,
#                 'is_available': True
#             }
#             links.append(link)
        
#         logger.debug(f"Normalized {len(amenities)} amenities for hotel {hotel_id}")
#         return amenities, links
    
#     def normalize_images(
#         self,
#         image_urls: List[str],
#         hotel_id: str
#     ) -> List[Dict[str, Any]]:
#         """
#         Normalize hotel images data.
        
#         Args:
#             image_urls: List of image URLs
#             hotel_id: Hotel identifier
            
#         Returns:
#             List of normalized image dictionaries
#         """
#         images = []
        
#         for idx, url in enumerate(image_urls):
#             if not url or not url.strip():
#                 continue
            
#             image_id = generate_unique_id('image', f"{hotel_id}_{idx}")
            
#             image = {
#                 'image_id': image_id,
#                 'hotel_id': hotel_id,
#                 'url': url.strip(),
#                 'image_type': 'hotel_photo',
#                 'caption': None,
#                 'display_order': idx
#             }
#             images.append(image)
        
#         logger.debug(f"Normalized {len(images)} images for hotel {hotel_id}")
#         return images
    
#     def normalize_reviews(
#         self,
#         reviews_list: List[Dict[str, Any]],
#         hotel_id: str
#     ) -> List[Dict[str, Any]]:
#         """
#         Normalize reviews data.
        
#         Args:
#             reviews_list: List of raw review dictionaries
#             hotel_id: Hotel identifier
            
#         Returns:
#             List of normalized review dictionaries
#         """
#         normalized_reviews = []
        
#         for review in reviews_list:
#             try:
#                 review_id = review.get('review_id') or generate_unique_id('review')
                
#                 normalized = {
#                     'review_id': review_id,
#                     'hotel_id': hotel_id,
#                     'rating': self._normalize_review_rating(review.get('rating')),
#                     'review_text': sanitize_text(review.get('review_text', ''), max_length=1000),
#                     'reviewer_name': sanitize_text(review.get('reviewer_name', 'Anonymous')),
#                     'review_date': review.get('review_date', datetime.now().strftime('%Y-%m-%d')),
#                     'source': review.get('source', 'Google Places')
#                 }
#                 normalized_reviews.append(normalized)
#             except Exception as e:
#                 logger.warning(f"Failed to normalize review: {e}")
#                 continue
        
#         logger.debug(f"Normalized {len(normalized_reviews)} reviews for hotel {hotel_id}")
#         return normalized_reviews
    
#     def normalize_attraction_data(
#         self,
#         raw_attraction: Dict[str, Any]
#     ) -> Optional[Dict[str, Any]]:
#         """
#         Normalize attraction data from Google Places.
        
#         Args:
#             raw_attraction: Raw attraction data
            
#         Returns:
#             Normalized attraction dictionary or None if invalid
#         """
#         try:
#             # Generate unique attraction ID
#             place_id = raw_attraction.get('place_id')
#             attraction_id = raw_attraction.get('attraction_id') or generate_unique_id('attraction', place_id)
            
#             # Extract and validate coordinates
#             latitude = raw_attraction.get('latitude')
#             longitude = raw_attraction.get('longitude')
            
#             if not validate_coordinates(latitude, longitude):
#                 logger.warning(f"Invalid coordinates for attraction: {raw_attraction.get('name')}")
#                 return None
            
#             normalized = {
#                 'attraction_id': attraction_id,
#                 'name': sanitize_text(raw_attraction.get('name', '')),
#                 'category': raw_attraction.get('category'),
#                 'address': sanitize_text(raw_attraction.get('address', '')),
#                 'latitude': float(latitude),
#                 'longitude': float(longitude),
#                 'rating': self._normalize_review_rating(raw_attraction.get('rating')),
#                 'description': sanitize_text(raw_attraction.get('description', '')),
#                 'image_url': raw_attraction.get('image_url'),
#                 'source': raw_attraction.get('source', 'Google Places')
#             }
            
#             # Validate final data
#             if not validate_attraction_data(normalized):
#                 logger.warning(f"Attraction data validation failed: {normalized.get('name')}")
#                 return None
            
#             logger.debug(f"Normalized attraction: {normalized['name']}")
#             return normalized
            
#         except Exception as e:
#             logger.error(f"Failed to normalize attraction data: {e}")
#             return None
    
#     def _extract_postal_code(self, address: str) -> Optional[str]:
#         """
#         Extract postal code from address string.
        
#         Args:
#             address: Full address string
            
#         Returns:
#             Postal code or None
#         """
#         import re
        
#         # Indian postal code pattern (6 digits)
#         pattern = r'\b\d{6}\b'
#         match = re.search(pattern, address)
#         return match.group(0) if match else None
    
#     def _normalize_rating(self, rating: Any) -> Optional[int]:
#         """
#         Normalize rating to integer star rating (1-5).
        
#         Args:
#             rating: Raw rating value
            
#         Returns:
#             Integer rating or None
#         """
#         try:
#             if rating is None:
#                 return None
            
#             rating_float = float(rating)
            
#             # Convert to 1-5 scale if needed
#             if rating_float > 5:
#                 rating_float = rating_float / 2  # Assume 10-point scale
            
#             # Round to nearest integer
#             return max(1, min(5, round(rating_float)))
#         except (ValueError, TypeError):
#             return None
    
#     def _normalize_review_rating(self, rating: Any) -> Optional[float]:
#         """
#         Normalize review rating to decimal (0.0-5.0).
        
#         Args:
#             rating: Raw rating value
            
#         Returns:
#             Float rating or None
#         """
#         try:
#             if rating is None:
#                 return None
            
#             rating_float = float(rating)
            
#             # Ensure within 0-5 range
#             return max(0.0, min(5.0, round(rating_float, 2)))
#         except (ValueError, TypeError):
#             return None
    
#     def generate_attraction_summary(self, attractions: List[Dict]) -> str:
#         """
#         Generate nearby attraction summary.
#         """

#         categories = list(set([
#             attraction.get('category', '')
#             for attraction in attractions
#             if attraction.get('category')
#         ]))

#         return ", ".join(categories)
    
#     def _categorize_amenity(self, amenity_name: str) -> str:
#         """
#         Categorize amenity based on name.
        
#         Args:
#             amenity_name: Amenity name
            
#         Returns:
#             Category string
#         """
#         name_lower = amenity_name.lower()
        
#         if any(word in name_lower for word in ['pool', 'spa', 'gym', 'fitness', 'sauna', 'jacuzzi']):
#             return 'wellness'
#         elif any(word in name_lower for word in ['restaurant', 'bar', 'cafe', 'dining', 'breakfast']):
#             return 'dining'
#         elif any(word in name_lower for word in ['wifi', 'internet', 'tv', 'cable']):
#             return 'technology'
#         elif any(word in name_lower for word in ['parking', 'valet', 'shuttle', 'airport']):
#             return 'transportation'
#         elif any(word in name_lower for word in ['meeting', 'conference', 'business', 'ballroom']):
#             return 'business'
#         elif any(word in name_lower for word in ['concierge', 'room service', 'laundry', 'housekeeping']):
#             return 'services'
#         else:
#             return 'general'
    
#     def save_normalized_data(self, data: Any, filename: str):
#         """
#         Save normalized data to JSON file.
        
#         Args:
#             data: Data to save
#             filename: Output filename
#         """
#         try:
#             filepath = self.processed_data_dir / filename
#             with open(filepath, 'w', encoding='utf-8') as f:
#                 json.dump(data, f, indent=2, ensure_ascii=False)
#             logger.info(f"Saved normalized data to {filepath}")
#         except Exception as e:
#             logger.error(f"Failed to save normalized data: {e}")
    
#     def load_raw_data(self, filename: str) -> Optional[Any]:
#         """
#         Load raw data from JSON file.
        
#         Args:
#             filename: Input filename
            
#         Returns:
#             Loaded data or None
#         """
#         try:
#             filepath = self.raw_data_dir / filename
#             with open(filepath, 'r', encoding='utf-8') as f:
#                 data = json.load(f)
#             logger.info(f"Loaded raw data from {filepath}")
#             return data
#         except Exception as e:
#             logger.error(f"Failed to load raw data from {filename}: {e}")
#             return None

"""
Data normalizer for Marriott Hotel AgenticAI System.
Cleans, validates, and structures scraped data for database insertion.
Enhanced for RAG pipelines and Travel Agent AI capabilities.
"""

import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime

from config.settings import RAW_DATA_DIR, PROCESSED_DATA_DIR
from utils.logger import setup_logger
from utils.validators import (
    validate_hotel_data,
    validate_attraction_data,
    sanitize_text,
    generate_unique_id,
    validate_coordinates
)

logger = setup_logger(__name__)


class DataNormalizer:
    """Normalizes and validates scraped data before database insertion."""

    def __init__(self):
        """Initialize data normalizer."""
        self.raw_data_dir = RAW_DATA_DIR
        self.processed_data_dir = PROCESSED_DATA_DIR
        self.processed_data_dir.mkdir(parents=True, exist_ok=True)

        logger.info("Data normalizer initialized")

    def normalize_hotel_data(
        self,
        raw_hotel: Dict[str, Any],
        detailed_info: Optional[Dict[str, Any]] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Normalize hotel data from Google Places and Marriott scraper.

        Args:
            raw_hotel: Raw hotel data from Google Places
            detailed_info: Additional details from Marriott scraper

        Returns:
            Normalized hotel dictionary or None if invalid
        """

        try:
            place_id = raw_hotel.get('place_id')
            hotel_id = generate_unique_id('hotel', place_id)

            latitude = raw_hotel.get('latitude')
            longitude = raw_hotel.get('longitude')

            if not validate_coordinates(latitude, longitude):
                logger.warning(
                    f"Invalid coordinates for hotel: {raw_hotel.get('name')}"
                )
                return None

            # ---------------------------------------------
            # Detailed fields from Google Places
            # ---------------------------------------------
            detailed_info = detailed_info or {}

            geometry = detailed_info.get('geometry', {})
            viewport = geometry.get('viewport', {})

            editorial_summary = detailed_info.get(
                'editorial_summary',
                {}
            ).get('overview', '')

            current_opening_hours = detailed_info.get(
                'current_opening_hours',
                {}
            )

            opening_hours = detailed_info.get(
                'opening_hours',
                {}
            )

            reviews = detailed_info.get('reviews', [])
            photos = detailed_info.get('photos', [])
            types = detailed_info.get('types', [])

            # ---------------------------------------------
            # Amenities extraction
            # ---------------------------------------------
            amenities = self._extract_amenities_from_types(types)

            # ---------------------------------------------
            # Review summaries
            # ---------------------------------------------
            review_summary = self.generate_review_summary(reviews)

            # ---------------------------------------------
            # Hotel category classification
            # ---------------------------------------------
            hotel_category = self._determine_hotel_category(
                raw_hotel,
                detailed_info
            )

            # ---------------------------------------------
            # Price tier normalization
            # ---------------------------------------------
            price_level = detailed_info.get('price_level')
            normalized_price_tier = self._normalize_price_level(price_level)

            # ---------------------------------------------
            # AI tags
            # ---------------------------------------------
            ai_tags = self._generate_ai_tags(
                raw_hotel,
                detailed_info,
                amenities
            )

            # ---------------------------------------------
            # Location intelligence
            # ---------------------------------------------
            location_keywords = self._generate_location_keywords(
                raw_hotel.get('city'),
                raw_hotel.get('state'),
                raw_hotel.get('address', '')
            )

            # ---------------------------------------------
            # Photo references
            # ---------------------------------------------
            photo_references = []

            for photo in photos[:10]:
                if photo.get('photo_reference'):
                    photo_references.append(
                        photo.get('photo_reference')
                    )

            # ---------------------------------------------
            # Final normalized object
            # ---------------------------------------------
            normalized = {
                # Core identity
                'hotel_id': hotel_id,
                'place_id': place_id,

                # Basic information
                'name': sanitize_text(raw_hotel.get('name', '')),
                'brand': raw_hotel.get('brand'),

                # Addressing
                'address': sanitize_text(
                    raw_hotel.get('address', '')
                ),
                'city': raw_hotel.get('city'),
                'state': raw_hotel.get('state'),
                'country': raw_hotel.get('country', 'India'),
                'postal_code': self._extract_postal_code(
                    raw_hotel.get('address', '')
                ),

                # Coordinates
                'latitude': float(latitude),
                'longitude': float(longitude),

                # Ratings
                'star_rating': self._normalize_rating(
                    raw_hotel.get('rating')
                ),
                'google_rating': self._normalize_review_rating(
                    raw_hotel.get('rating')
                ),
                'user_ratings_total': raw_hotel.get(
                    'user_ratings_total',
                    0
                ) or 0,

                # Contact
                'phone': detailed_info.get(
                    'formatted_phone_number'
                ),
                'international_phone': detailed_info.get(
                    'international_phone_number'
                ),
                'website': detailed_info.get('website'),
                'google_maps_url': detailed_info.get('url'),
                'email': None,

                # Hotel metadata
                'category': hotel_category,
                'price_level': price_level,
                'price_tier': normalized_price_tier,
                'business_status': detailed_info.get(
                    'business_status'
                ),

                # Description fields
                'description': sanitize_text(
                    editorial_summary,
                    max_length=3000
                ),
                'ai_description': self._generate_ai_description(
                    raw_hotel,
                    detailed_info,
                    amenities,
                    hotel_category
                ),

                # Reviews
                'review_summary': sanitize_text(
                    review_summary,
                    max_length=5000
                ),

                # Amenities
                'amenities_summary': ', '.join(
                    amenities[:30]
                ),
                'amenities_count': len(amenities),

                # Operational info
                'check_in_time': '15:00',
                'check_out_time': '11:00',

                # Opening hours
                'weekday_opening_hours': current_opening_hours.get(
                    'weekday_text',
                    []
                ),
                'is_open_now': opening_hours.get(
                    'open_now'
                ),

                # Photos
                'photo_references': photo_references,
                'photo_count': len(photo_references),

                # Travel AI enrichment
                'ai_tags': ai_tags,
                'location_keywords': location_keywords,
                'travel_keywords': self._generate_travel_keywords(
                    hotel_category,
                    amenities,
                    raw_hotel,
                    detailed_info
                ),

                # Search optimization
                'types': types,
                'primary_type': types[0] if types else None,

                # Geography enrichment
                'viewport': viewport,

                # Metadata
                'source': 'Google Places',
                'last_updated': datetime.now().isoformat()
            }

            # Merge additional Marriott scraper fields
            if detailed_info:
                normalized.update({
                    'check_in_time': detailed_info.get(
                        'check_in_time',
                        normalized['check_in_time']
                    ),
                    'check_out_time': detailed_info.get(
                        'check_out_time',
                        normalized['check_out_time']
                    )
                })

            if not validate_hotel_data(normalized):
                logger.warning(
                    f"Hotel data validation failed: "
                    f"{normalized.get('name')}"
                )
                return None

            logger.debug(
                f"Normalized hotel: {normalized['name']}"
            )

            return normalized

        except TypeError as e:
            logger.error(
                f"Type error normalizing hotel '{raw_hotel.get('name', 'Unknown')}': {e}\n"
                f"Latitude: {raw_hotel.get('latitude')} (type: {type(raw_hotel.get('latitude'))})\n"
                f"Longitude: {raw_hotel.get('longitude')} (type: {type(raw_hotel.get('longitude'))})\n"
                f"Star Rating: {raw_hotel.get('star_rating')} (type: {type(raw_hotel.get('star_rating'))})"
            )
            return None

    def generate_review_summary(
        self,
        reviews: List[Dict]
    ) -> str:
        """
        Generate summarized review text for RAG context.
        """

        if not reviews:
            return ""

        review_texts = []

        for review in reviews:
            rating = review.get('rating')
            text = review.get('text', '')

            if text:
                review_texts.append(
                    f"Rating {rating}: {text}"
                )

        combined_text = " ".join(review_texts)

        return sanitize_text(
            combined_text,
            max_length=5000
        )

    def normalize_amenities(
        self,
        amenities_list: List[str],
        hotel_id: str
    ) -> tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:

        amenities = []
        links = []

        unique_amenities = set()

        for amenity_name in amenities_list:

            if not amenity_name:
                continue

            clean_name = sanitize_text(
                amenity_name
            )

            if not clean_name:
                continue

            if clean_name.lower() in unique_amenities:
                continue

            unique_amenities.add(
                clean_name.lower()
            )

            amenity_id = generate_unique_id(
                'amenity',
                clean_name.lower().replace(' ', '_')
            )

            amenity = {
                'amenity_id': amenity_id,
                'name': clean_name,
                'category': self._categorize_amenity(
                    clean_name
                ),
                'icon_url': None,
                'search_keywords': self._generate_amenity_keywords(
                    clean_name
                )
            }

            amenities.append(amenity)

            links.append({
                'hotel_id': hotel_id,
                'amenity_id': amenity_id,
                'is_available': True
            })

        logger.debug(
            f"Normalized {len(amenities)} amenities "
            f"for hotel {hotel_id}"
        )

        return amenities, links

    def normalize_images(
        self,
        image_urls: List[str],
        hotel_id: str
    ) -> List[Dict[str, Any]]:

        images = []

        for idx, url in enumerate(image_urls):

            if not url:
                continue

            image_id = generate_unique_id(
                'image',
                f"{hotel_id}_{idx}"
            )

            image_type = self._classify_image_type(
                idx
            )

            images.append({
                'image_id': image_id,
                'hotel_id': hotel_id,
                'url': url.strip(),
                'image_type': image_type,
                'caption': None,
                'display_order': idx
            })

        logger.debug(
            f"Normalized {len(images)} images "
            f"for hotel {hotel_id}"
        )

        return images

    def normalize_reviews(
        self,
        reviews_list: List[Dict[str, Any]],
        hotel_id: str
    ) -> List[Dict[str, Any]]:

        normalized_reviews = []

        for review in reviews_list:

            try:
                review_id = review.get(
                    'review_id'
                ) or generate_unique_id(
                    'review'
                )

                normalized_reviews.append({
                    'review_id': review_id,
                    'hotel_id': hotel_id,
                    'rating': self._normalize_review_rating(
                        review.get('rating')
                    ),
                    'review_text': sanitize_text(
                        review.get('review_text', ''),
                        max_length=2000
                    ),
                    'reviewer_name': sanitize_text(
                        review.get(
                            'reviewer_name',
                            'Anonymous'
                        )
                    ),
                    'review_date': review.get(
                        'review_date',
                        datetime.now().strftime('%Y-%m-%d')
                    ),
                    'source': review.get(
                        'source',
                        'Google Places'
                    ),

                    # RAG enrichment
                    'sentiment': self._estimate_sentiment(
                        review.get('rating')
                    ),
                    'travel_topics': self._extract_review_topics(
                        review.get('review_text', '')
                    )
                })

            except Exception as e:
                logger.warning(
                    f"Failed to normalize review: {e}"
                )
                continue

        logger.debug(
            f"Normalized {len(normalized_reviews)} reviews "
            f"for hotel {hotel_id}"
        )

        return normalized_reviews

    def normalize_attraction_data(
        self,
        raw_attraction: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:

        try:
            place_id = raw_attraction.get(
                'place_id'
            )

            attraction_id = raw_attraction.get(
                'attraction_id'
            ) or generate_unique_id(
                'attraction',
                place_id
            )

            latitude = raw_attraction.get(
                'latitude'
            )
            longitude = raw_attraction.get(
                'longitude'
            )

            if not validate_coordinates(
                latitude,
                longitude
            ):
                logger.warning(
                    f"Invalid coordinates for attraction: "
                    f"{raw_attraction.get('name')}"
                )
                return None

            normalized = {
                'attraction_id': attraction_id,
                'place_id': place_id,

                'name': sanitize_text(
                    raw_attraction.get('name', '')
                ),

                'category': raw_attraction.get(
                    'category'
                ),

                'address': sanitize_text(
                    raw_attraction.get('address', '')
                ),

                'latitude': float(latitude),
                'longitude': float(longitude),

                'rating': self._normalize_review_rating(
                    raw_attraction.get('rating')
                ),

                'description': sanitize_text(
                    raw_attraction.get(
                        'description',
                        ''
                    ),
                    max_length=2000
                ),

                'image_url': raw_attraction.get(
                    'image_url'
                ),

                'source': raw_attraction.get(
                    'source',
                    'Google Places'
                ),

                # AI fields
                'travel_relevance_score': self._calculate_attraction_relevance(
                    raw_attraction
                ),

                'search_keywords': self._generate_attraction_keywords(
                    raw_attraction
                )
            }

            if not validate_attraction_data(
                normalized
            ):
                logger.warning(
                    f"Attraction data validation failed: "
                    f"{normalized.get('name')}"
                )
                return None

            logger.debug(
                f"Normalized attraction: "
                f"{normalized['name']}"
            )

            return normalized

        except Exception as e:
            logger.error(
                f"Failed to normalize attraction data: {e}"
            )
            return None

    # ==========================================================
    # HELPER METHODS
    # ==========================================================

    def _extract_postal_code(
        self,
        address: str
    ) -> Optional[str]:

        import re

        pattern = r'\b\d{6}\b'

        match = re.search(
            pattern,
            address
        )

        return match.group(0) if match else None

    def _normalize_rating(
        self,
        rating: Any
    ) -> Optional[int]:

        try:
            if rating is None:
                return None

            rating_float = float(rating)

            if rating_float > 5:
                rating_float = rating_float / 2

            return max(
                1,
                min(5, round(rating_float))
            )

        except (ValueError, TypeError):
            return None

    def _normalize_review_rating(
        self,
        rating: Any
    ) -> Optional[float]:

        try:
            if rating is None:
                return None

            rating_float = float(rating)

            return max(
                0.0,
                min(5.0, round(rating_float, 2))
            )

        except (ValueError, TypeError):
            return None

    def generate_attraction_summary(
        self,
        attractions: List[Dict]
    ) -> str:

        categories = list(set([
            attraction.get('category', '')
            for attraction in attractions
            if attraction.get('category')
        ]))

        return ", ".join(categories)

    def _categorize_amenity(
        self,
        amenity_name: str
    ) -> str:

        name_lower = amenity_name.lower()

        if any(word in name_lower for word in [
            'pool', 'spa', 'gym',
            'fitness', 'sauna', 'jacuzzi'
        ]):
            return 'wellness'

        elif any(word in name_lower for word in [
            'restaurant', 'bar',
            'cafe', 'dining',
            'breakfast'
        ]):
            return 'dining'

        elif any(word in name_lower for word in [
            'wifi', 'internet',
            'tv', 'cable'
        ]):
            return 'technology'

        elif any(word in name_lower for word in [
            'parking', 'valet',
            'shuttle', 'airport'
        ]):
            return 'transportation'

        elif any(word in name_lower for word in [
            'meeting', 'conference',
            'business', 'ballroom'
        ]):
            return 'business'

        elif any(word in name_lower for word in [
            'concierge', 'room service',
            'laundry', 'housekeeping'
        ]):
            return 'services'

        return 'general'

    # ==========================================================
    # AI + RAG ENHANCEMENT HELPERS
    # ==========================================================

    def _extract_amenities_from_types(
        self,
        types_list: List[str]
    ) -> List[str]:

        mapping = {
            'spa': 'Spa',
            'gym': 'Fitness Center',
            'restaurant': 'Restaurant',
            'bar': 'Bar',
            'lodging': 'Luxury Accommodation',
            'meal_takeaway': 'Dining',
            'cafe': 'Cafe',
            'airport': 'Airport Access'
        }

        amenities = []

        for item in types_list:
            if item in mapping:
                amenities.append(mapping[item])

        return list(set(amenities))

    def _determine_hotel_category(
        self,
        raw_hotel: Dict,
        detailed_info: Dict
    ) -> str:

        rating = raw_hotel.get('rating', 0)
        if rating is None:
            rating = 0

        if rating >= 4.5:
            return 'Luxury'

        if rating >= 4.0:
            return 'Premium'

        return 'Standard'

    def _normalize_price_level(
        self,
        price_level
    ) -> Optional[str]:

        mapping = {
            0: 'Free',
            1: 'Budget',
            2: 'Mid-range',
            3: 'Premium',
            4: 'Luxury'
        }

        return mapping.get(price_level)

    def _generate_ai_tags(
        self,
        raw_hotel,
        detailed_info,
        amenities
    ) -> List[str]:

        tags = []

        rating = raw_hotel.get('rating', 0)

        if rating is not None and rating >= 4.5:
            tags.append('highly_rated')

        for amenity in amenities:
            tags.append(
                amenity.lower().replace(' ', '_')
            )

        city = raw_hotel.get('city', '')

        if city:
            tags.append(
                city.lower().replace(' ', '_')
            )

        return list(set(tags))

    def _generate_location_keywords(
        self,
        city,
        state,
        address
    ) -> List[str]:

        keywords = []

        if city:
            keywords.append(city)

        if state:
            keywords.append(state)

        if address:
            address_parts = address.split(',')

            keywords.extend([
                part.strip()
                for part in address_parts[:5]
            ])

        return list(set(keywords))

    def _generate_travel_keywords(
        self,
        hotel_category,
        amenities,
        raw_hotel,
        detailed_info
    ) -> List[str]:

        keywords = []

        keywords.append(hotel_category)

        keywords.extend(amenities)

        hotel_name = raw_hotel.get('name', '')

        if 'airport' in hotel_name.lower():
            keywords.append('airport_hotel')

        if 'resort' in hotel_name.lower():
            keywords.append('resort')

        if 'business' in hotel_name.lower():
            keywords.append('business_hotel')

        return list(set(keywords))

    def _generate_ai_description(
        self,
        raw_hotel,
        detailed_info,
        amenities,
        category
    ) -> str:

        hotel_name = raw_hotel.get('name', '')
        city = raw_hotel.get('city', '')
        rating = raw_hotel.get('rating')

        amenity_text = ", ".join(amenities[:10])

        return (
            f"{hotel_name} is a {category} hotel located in "
            f"{city}. The hotel has a Google rating of "
            f"{rating} and offers amenities such as "
            f"{amenity_text}."
        )

    def _generate_amenity_keywords(
        self,
        amenity_name
    ) -> List[str]:

        return amenity_name.lower().split()

    def _classify_image_type(
        self,
        index
    ) -> str:

        if index == 0:
            return 'primary'

        if index <= 3:
            return 'room'

        return 'general'

    def _estimate_sentiment(
        self,
        rating
    ) -> str:

        if rating is None:
            return 'neutral'

        if rating >= 4:
            return 'positive'

        if rating <= 2:
            return 'negative'

        return 'neutral'

    def _extract_review_topics(
        self,
        text
    ) -> List[str]:

        topics = []

        text = text.lower()

        topic_keywords = {
            'service': ['service', 'staff'],
            'cleanliness': ['clean', 'hygiene'],
            'food': ['food', 'restaurant'],
            'location': ['location', 'nearby'],
            'room': ['room', 'bed']
        }

        for topic, words in topic_keywords.items():

            if any(word in text for word in words):
                topics.append(topic)

        return topics

    def _calculate_attraction_relevance(
        self,
        attraction
    ) -> float:

        rating = attraction.get('rating', 0)
        if rating is None:
            rating = 0
        
        user_ratings = attraction.get(
            'user_ratings_total',
            0
        )

        if user_ratings is None:
            user_ratings = 0

        score = (rating * 0.7) + (
            min(user_ratings / 1000, 5) * 0.3
        )

        return round(score, 2)

    def _generate_attraction_keywords(
        self,
        attraction
    ) -> List[str]:

        keywords = []

        name = attraction.get('name', '')
        category = attraction.get('category', '')

        if name:
            keywords.extend(name.lower().split())

        if category:
            keywords.append(category.lower())

        return list(set(keywords))

    # ==========================================================
    # FILE IO
    # ==========================================================

    def save_normalized_data(
        self,
        data: Any,
        filename: str
    ):

        try:
            filepath = self.processed_data_dir / filename

            with open(
                filepath,
                'w',
                encoding='utf-8'
            ) as f:
                json.dump(
                    data,
                    f,
                    indent=2,
                    ensure_ascii=False
                )

            logger.info(
                f"Saved normalized data to {filepath}"
            )

        except Exception as e:
            logger.error(
                f"Failed to save normalized data: {e}"
            )

    def load_raw_data(
        self,
        filename: str
    ) -> Optional[Any]:

        try:
            filepath = self.raw_data_dir / filename

            with open(
                filepath,
                'r',
                encoding='utf-8'
            ) as f:

                data = json.load(f)

            logger.info(
                f"Loaded raw data from {filepath}"
            )

            return data

        except Exception as e:
            logger.error(
                f"Failed to load raw data from {filename}: {e}"
            )

            return None