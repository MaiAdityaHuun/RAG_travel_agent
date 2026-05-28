"""
Distance calculator for computing distances between coordinates.
Uses Haversine formula for accurate geographic distance calculation.
"""
import math
from typing import Tuple
from utils.logger import setup_logger

logger = setup_logger(__name__)


def calculate_haversine_distance(
    lat1: float,
    lon1: float,
    lat2: float,
    lon2: float
) -> float:
    """
    Calculate the great circle distance between two points on Earth.
    Uses the Haversine formula.
    
    Args:
        lat1: Latitude of first point
        lon1: Longitude of first point
        lat2: Latitude of second point
        lon2: Longitude of second point
        
    Returns:
        Distance in kilometers
    """
    try:
        # Earth's radius in kilometers
        R = 6371.0
        
        # Convert degrees to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Differences
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        # Haversine formula
        a = math.sin(dlat / 2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon / 2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        distance = R * c
        
        return distance
        
    except Exception as e:
        logger.error(f"Failed to calculate distance: {e}")
        return 0.0


def calculate_distances_batch(
    origin: Tuple[float, float],
    destinations: list[Tuple[float, float]]
) -> list[float]:
    """
    Calculate distances from one origin to multiple destinations.
    
    Args:
        origin: Tuple of (latitude, longitude) for origin point
        destinations: List of (latitude, longitude) tuples for destinations
        
    Returns:
        List of distances in kilometers
    """
    try:
        origin_lat, origin_lon = origin
        distances = []
        
        for dest_lat, dest_lon in destinations:
            distance = calculate_haversine_distance(
                origin_lat,
                origin_lon,
                dest_lat,
                dest_lon
            )
            distances.append(distance)
        
        return distances
        
    except Exception as e:
        logger.error(f"Failed to calculate batch distances: {e}")
        return []