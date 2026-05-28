"""
Data validation utilities for Marriott Hotel AgenticAI System.
Validates scraped data, coordinates, and database inputs.
"""
import re
from typing import Optional, Dict, Any, List
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)


def validate_coordinates(latitude: float, longitude: float) -> bool:
    """
    Validate geographic coordinates.
    
    Args:
        latitude: Latitude value
        longitude: Longitude value
        
    Returns:
        True if coordinates are valid, False otherwise
    """
    try:
        lat = float(latitude)
        lon = float(longitude)
        
        if not (-90 <= lat <= 90):
            logger.warning(f"Invalid latitude: {lat} (must be between -90 and 90)")
            return False
        
        if not (-180 <= lon <= 180):
            logger.warning(f"Invalid longitude: {lon} (must be between -180 and 180)")
            return False
        
        return True
    except (ValueError, TypeError) as e:
        logger.warning(f"Invalid coordinate format: {e}")
        return False


def validate_email(email: Optional[str]) -> bool:
    """
    Validate email address format.
    
    Args:
        email: Email address to validate
        
    Returns:
        True if email is valid or None, False otherwise
    """
    if email is None or email == '':
        return True  # Allow empty emails
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return True
    
    logger.warning(f"Invalid email format: {email}")
    return False


def validate_phone(phone: Optional[str]) -> bool:
    """
    Validate phone number format (basic validation).
    
    Args:
        phone: Phone number to validate
        
    Returns:
        True if phone is valid or None, False otherwise
    """
    if phone is None or phone == '':
        return True  # Allow empty phone numbers
    
    # Remove common separators
    cleaned = re.sub(r'[\s\-\(\)\+]', '', phone)
    
    # Check if it contains only digits and is reasonable length
    if cleaned.isdigit() and 10 <= len(cleaned) <= 15:
        return True
    
    logger.warning(f"Invalid phone format: {phone}")
    return False


def validate_url(url: Optional[str]) -> bool:
    """
    Validate URL format.
    
    Args:
        url: URL to validate
        
    Returns:
        True if URL is valid or None, False otherwise
    """
    if url is None or url == '':
        return True  # Allow empty URLs
    
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    if re.match(pattern, url, re.IGNORECASE):
        return True
    
    logger.warning(f"Invalid URL format: {url}")
    return False


def validate_rating(rating: Optional[float], min_val: float = 0.0, max_val: float = 5.0) -> bool:
    """
    Validate rating value.
    
    Args:
        rating: Rating value to validate
        min_val: Minimum allowed rating
        max_val: Maximum allowed rating
        
    Returns:
        True if rating is valid or None, False otherwise
    """
    if rating is None:
        return True  # Allow None ratings
    
    try:
        rating_float = float(rating)
        if min_val <= rating_float <= max_val:
            return True
        
        logger.warning(f"Rating {rating} out of range ({min_val}-{max_val})")
        return False
    except (ValueError, TypeError) as e:
        logger.warning(f"Invalid rating format: {e}")
        return False


def validate_hotel_data(hotel_data: Dict[str, Any]) -> bool:
    """
    Validate hotel data before insertion.
    
    Args:
        hotel_data: Dictionary containing hotel information
        
    Returns:
        True if valid, False otherwise
    """
    # Required fields
    required_fields = ['hotel_id', 'name']
    
    for field in required_fields:
        if not hotel_data.get(field):
            logger.error(f"Missing required field: {field}")
            return False
    
    # ✅ Validate numeric fields with None-safety
    latitude = hotel_data.get('latitude')
    longitude = hotel_data.get('longitude')
    star_rating = hotel_data.get('star_rating')
    
    # Only validate if values are present
    if latitude is not None:
        try:
            lat_val = float(latitude)
            if not (-90 <= lat_val <= 90):
                logger.error(f"Invalid latitude: {latitude}")
                return False
        except (ValueError, TypeError):
            logger.error(f"Invalid latitude type: {latitude}")
            return False
    
    if longitude is not None:
        try:
            lon_val = float(longitude)
            if not (-180 <= lon_val <= 180):
                logger.error(f"Invalid longitude: {longitude}")
                return False
        except (ValueError, TypeError):
            logger.error(f"Invalid longitude type: {longitude}")
            return False
    
    if star_rating is not None:
        try:
            rating_val = int(star_rating)
            if not (1 <= rating_val <= 5):
                logger.error(f"Invalid star_rating: {star_rating}")
                return False
        except (ValueError, TypeError):
            logger.error(f"Invalid star_rating type: {star_rating}")
            return False
    
    return True

def validate_attraction_data(attraction_data: Dict[str, Any]) -> bool:
    """
    Validate attraction data dictionary.
    
    Args:
        attraction_data: Dictionary containing attraction information
        
    Returns:
        True if all required fields are valid, False otherwise
    """
    required_fields = ['name', 'latitude', 'longitude']
    
    # Check required fields
    for field in required_fields:
        if field not in attraction_data or attraction_data[field] is None:
            logger.error(f"Missing required field in attraction: {field}")
            return False
    
    # Validate coordinates
    if not validate_coordinates(attraction_data['latitude'], attraction_data['longitude']):
        return False
    
    # Validate rating if present
    if 'rating' in attraction_data and not validate_rating(attraction_data.get('rating')):
        return False
    
    return True


def sanitize_text(text: Optional[str], max_length: Optional[int] = None) -> str:
    """
    Sanitize text input by removing extra whitespace and limiting length.
    
    Args:
        text: Text to sanitize
        max_length: Maximum allowed length (None for no limit)
        
    Returns:
        Sanitized text string
    """
    if text is None:
        return ''
    
    # Remove extra whitespace
    sanitized = ' '.join(str(text).split())
    
    # Limit length if specified
    if max_length and len(sanitized) > max_length:
        sanitized = sanitized[:max_length].rsplit(' ', 1)[0] + '...'
    
    return sanitized


def generate_unique_id(prefix: str, source_id: Optional[str] = None) -> str:
    """
    Generate a unique ID for database records.
    
    Args:
        prefix: Prefix for the ID (e.g., 'hotel', 'attraction')
        source_id: Source identifier (e.g., Google Place ID)
        
    Returns:
        Unique identifier string
    """
    if source_id:
        # Use source ID if available
        sanitized_id = re.sub(r'[^a-zA-Z0-9_-]', '_', str(source_id))
        return f"{prefix}_{sanitized_id}"
    else:
        # Generate timestamp-based ID
        timestamp = datetime.now().strftime('%Y%m%d%H%M%S%f')
        return f"{prefix}_{timestamp}"