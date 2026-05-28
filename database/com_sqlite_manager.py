# """
# SQLite database manager for Marriott Hotel AgenticAI System.
# Handles schema creation, CRUD operations, and data persistence.
# """
# import sqlite3
# from pathlib import Path
# from typing import Optional, List, Dict, Any, Tuple
# from contextlib import contextmanager
# from datetime import datetime
# from config.settings import SQLITE_DB_PATH
# from utils.logger import setup_logger
# from utils.validators import validate_hotel_data, validate_attraction_data

# logger = setup_logger(__name__)


# class SQLiteManager:
#     """Manages SQLite database operations for hotel and attraction data."""
    
#     def __init__(self, db_path: Path = SQLITE_DB_PATH):
#         """
#         Initialize SQLite manager.
        
#         Args:
#             db_path: Path to SQLite database file
#         """
#         self.db_path = db_path
#         self.db_path.parent.mkdir(parents=True, exist_ok=True)
#         logger.info(f"SQLite database path: {self.db_path}")
    
#     @contextmanager
#     def get_connection(self):
#         """
#         Context manager for database connections.
        
#         Yields:
#             sqlite3.Connection: Database connection
#         """
#         conn = sqlite3.connect(self.db_path)
#         conn.row_factory = sqlite3.Row  # Enable column access by name
#         try:
#             yield conn
#             conn.commit()
#         except Exception as e:
#             conn.rollback()
#             logger.error(f"Database error: {e}")
#             raise
#         finally:
#             conn.close()
    
#     def create_schema(self):
#         """Create all database tables and indexes."""
#         logger.info("Creating database schema...")
        
#         with self.get_connection() as conn:
#             cursor = conn.cursor()
            
#             # Hotels Table
#             cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS hotels (
#                     hotel_id VARCHAR(50) PRIMARY KEY,
#                     name VARCHAR(255) NOT NULL,
#                     brand VARCHAR(100),
#                     address TEXT,
#                     city VARCHAR(100),
#                     state VARCHAR(100),
#                     country VARCHAR(50) DEFAULT 'India',
#                     postal_code VARCHAR(20),
#                     latitude DECIMAL(10, 8),
#                     longitude DECIMAL(11, 8),
#                     star_rating INTEGER,
#                     category VARCHAR(50),
#                     phone VARCHAR(50),
#                     email VARCHAR(100),
#                     website VARCHAR(255),
#                     description TEXT,
#                     check_in_time TIME,
#                     check_out_time TIME,
#                     created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#                     updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
#                 )
#             """)
            
#             # Amenities Master Table
#             cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS amenities (
#                     amenity_id VARCHAR(50) PRIMARY KEY,
#                     name VARCHAR(100) NOT NULL UNIQUE,
#                     category VARCHAR(50),
#                     icon_url VARCHAR(255)
#                 )
#             """)
            
#             # Hotel Amenities Junction
#             cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS hotel_amenities (
#                     hotel_id VARCHAR(50),
#                     amenity_id VARCHAR(50),
#                     is_available BOOLEAN DEFAULT TRUE,
#                     PRIMARY KEY (hotel_id, amenity_id),
#                     FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
#                     FOREIGN KEY (amenity_id) REFERENCES amenities(amenity_id) ON DELETE CASCADE
#                 )
#             """)
            
#             # Hotel Images
#             cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS hotel_images (
#                     image_id VARCHAR(50) PRIMARY KEY,
#                     hotel_id VARCHAR(50),
#                     url VARCHAR(500) NOT NULL,
#                     image_type VARCHAR(50),
#                     caption TEXT,
#                     display_order INTEGER,
#                     FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE
#                 )
#             """)
            
#             # Reviews
#             cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS reviews (
#                     review_id VARCHAR(50) PRIMARY KEY,
#                     hotel_id VARCHAR(50),
#                     rating DECIMAL(3, 2),
#                     review_text TEXT,
#                     reviewer_name VARCHAR(100),
#                     review_date DATE,
#                     source VARCHAR(50),
#                     FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE
#                 )
#             """)
            
#             # Local Attractions
#             cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS local_attractions (
#                     attraction_id VARCHAR(50) PRIMARY KEY,
#                     name VARCHAR(255) NOT NULL,
#                     category VARCHAR(100),
#                     address TEXT,
#                     latitude DECIMAL(10, 8),
#                     longitude DECIMAL(11, 8),
#                     rating DECIMAL(3, 2),
#                     description TEXT,
#                     image_url VARCHAR(500),
#                     source VARCHAR(50)
#                 )
#             """)
            
#             # Hotel-Attraction Mapping
#             cursor.execute("""
#                 CREATE TABLE IF NOT EXISTS hotel_attractions (
#                     hotel_id VARCHAR(50),
#                     attraction_id VARCHAR(50),
#                     distance_km DECIMAL(5, 2),
#                     PRIMARY KEY (hotel_id, attraction_id),
#                     FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
#                     FOREIGN KEY (attraction_id) REFERENCES local_attractions(attraction_id) ON DELETE CASCADE
#                 )
#             """)
            
#             # Create indexes for better query performance
#             cursor.execute("CREATE INDEX IF NOT EXISTS idx_hotels_city ON hotels(city)")
#             cursor.execute("CREATE INDEX IF NOT EXISTS idx_hotels_state ON hotels(state)")
#             cursor.execute("CREATE INDEX IF NOT EXISTS idx_hotels_brand ON hotels(brand)")
#             cursor.execute("CREATE INDEX IF NOT EXISTS idx_hotels_category ON hotels(category)")
#             cursor.execute("CREATE INDEX IF NOT EXISTS idx_hotels_rating ON hotels(star_rating)")
#             cursor.execute("CREATE INDEX IF NOT EXISTS idx_attractions_category ON local_attractions(category)")
#             cursor.execute("CREATE INDEX IF NOT EXISTS idx_reviews_hotel ON reviews(hotel_id)")
#             cursor.execute("CREATE INDEX IF NOT EXISTS idx_images_hotel ON hotel_images(hotel_id)")
            
#             logger.info("Database schema created successfully")
    
#     def insert_hotel(self, hotel_data: Dict[str, Any]) -> bool:
#         """
#         Insert a hotel record.
        
#         Args:
#             hotel_data: Dictionary containing hotel information
            
#         Returns:
#             True if successful, False otherwise
#         """
#         if not validate_hotel_data(hotel_data):
#             logger.error(f"Invalid hotel data: {hotel_data.get('name', 'Unknown')}")
#             return False
        
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT OR REPLACE INTO hotels (
#                         hotel_id, name, brand, address, city, state, country,
#                         postal_code, latitude, longitude, star_rating, category,
#                         phone, email, website, description, check_in_time,
#                         check_out_time, updated_at
#                     ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#                 """, (
#                     hotel_data['hotel_id'],
#                     hotel_data['name'],
#                     hotel_data.get('brand'),
#                     hotel_data.get('address'),
#                     hotel_data.get('city'),
#                     hotel_data.get('state'),
#                     hotel_data.get('country', 'India'),
#                     hotel_data.get('postal_code'),
#                     hotel_data['latitude'],
#                     hotel_data['longitude'],
#                     hotel_data.get('star_rating'),
#                     hotel_data.get('category'),
#                     hotel_data.get('phone'),
#                     hotel_data.get('email'),
#                     hotel_data.get('website'),
#                     hotel_data.get('description'),
#                     hotel_data.get('check_in_time'),
#                     hotel_data.get('check_out_time'),
#                     datetime.now().isoformat()
#                 ))
#                 logger.debug(f"Inserted hotel: {hotel_data['name']}")
#                 return True
#         except Exception as e:
#             logger.error(f"Failed to insert hotel {hotel_data.get('name')}: {e}")
#             return False
    
#     def insert_amenity(self, amenity_id: str, name: str, category: Optional[str] = None, 
#                       icon_url: Optional[str] = None) -> bool:
#         """
#         Insert an amenity record.
        
#         Args:
#             amenity_id: Unique amenity identifier
#             name: Amenity name
#             category: Amenity category
#             icon_url: URL to amenity icon
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT OR IGNORE INTO amenities (amenity_id, name, category, icon_url)
#                     VALUES (?, ?, ?, ?)
#                 """, (amenity_id, name, category, icon_url))
#                 return True
#         except Exception as e:
#             logger.error(f"Failed to insert amenity {name}: {e}")
#             return False
    
#     def link_hotel_amenity(self, hotel_id: str, amenity_id: str, is_available: bool = True) -> bool:
#         """
#         Link a hotel to an amenity.
        
#         Args:
#             hotel_id: Hotel identifier
#             amenity_id: Amenity identifier
#             is_available: Whether amenity is currently available
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT OR REPLACE INTO hotel_amenities (hotel_id, amenity_id, is_available)
#                     VALUES (?, ?, ?)
#                 """, (hotel_id, amenity_id, is_available))
#                 return True
#         except Exception as e:
#             logger.error(f"Failed to link hotel {hotel_id} to amenity {amenity_id}: {e}")
#             return False
    
#     def insert_hotel_image(self, image_data: Dict[str, Any]) -> bool:
#         """
#         Insert a hotel image record.
        
#         Args:
#             image_data: Dictionary containing image information
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT OR REPLACE INTO hotel_images (
#                         image_id, hotel_id, url, image_type, caption, display_order
#                     ) VALUES (?, ?, ?, ?, ?, ?)
#                 """, (
#                     image_data['image_id'],
#                     image_data['hotel_id'],
#                     image_data['url'],
#                     image_data.get('image_type'),
#                     image_data.get('caption'),
#                     image_data.get('display_order', 0)
#                 ))
#                 return True
#         except Exception as e:
#             logger.error(f"Failed to insert image: {e}")
#             return False
    
#     def insert_review(self, review_data: Dict[str, Any]) -> bool:
#         """
#         Insert a review record.
        
#         Args:
#             review_data: Dictionary containing review information
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT OR REPLACE INTO reviews (
#                         review_id, hotel_id, rating, review_text, reviewer_name,
#                         review_date, source
#                     ) VALUES (?, ?, ?, ?, ?, ?, ?)
#                 """, (
#                     review_data['review_id'],
#                     review_data['hotel_id'],
#                     review_data.get('rating'),
#                     review_data.get('review_text'),
#                     review_data.get('reviewer_name'),
#                     review_data.get('review_date'),
#                     review_data.get('source')
#                 ))
#                 return True
#         except Exception as e:
#             logger.error(f"Failed to insert review: {e}")
#             return False
    
#     def insert_attraction(self, attraction_data: Dict[str, Any]) -> bool:
#         """
#         Insert an attraction record.
        
#         Args:
#             attraction_data: Dictionary containing attraction information
            
#         Returns:
#             True if successful, False otherwise
#         """
#         if not validate_attraction_data(attraction_data):
#             logger.error(f"Invalid attraction data: {attraction_data.get('name', 'Unknown')}")
#             return False
        
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT OR REPLACE INTO local_attractions (
#                         attraction_id, name, category, address, latitude, longitude,
#                         rating, description, image_url, source
#                     ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
#                 """, (
#                     attraction_data['attraction_id'],
#                     attraction_data['name'],
#                     attraction_data.get('category'),
#                     attraction_data.get('address'),
#                     attraction_data['latitude'],
#                     attraction_data['longitude'],
#                     attraction_data.get('rating'),
#                     attraction_data.get('description'),
#                     attraction_data.get('image_url'),
#                     attraction_data.get('source')
#                 ))
#                 logger.debug(f"Inserted attraction: {attraction_data['name']}")
#                 return True
#         except Exception as e:
#             logger.error(f"Failed to insert attraction {attraction_data.get('name')}: {e}")
#             return False
    
#     def link_hotel_attraction(self, hotel_id: str, attraction_id: str, distance_km: float) -> bool:
#         """
#         Link a hotel to a nearby attraction.
        
#         Args:
#             hotel_id: Hotel identifier
#             attraction_id: Attraction identifier
#             distance_km: Distance in kilometers
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     INSERT OR REPLACE INTO hotel_attractions (hotel_id, attraction_id, distance_km)
#                     VALUES (?, ?, ?)
#                 """, (hotel_id, attraction_id, distance_km))
#                 return True
#         except Exception as e:
#             logger.error(f"Failed to link hotel {hotel_id} to attraction {attraction_id}: {e}")
#             return False
    
#     def get_hotel(self, hotel_id: str) -> Optional[Dict[str, Any]]:
#         """
#         Retrieve a hotel by ID.
        
#         Args:
#             hotel_id: Hotel identifier
            
#         Returns:
#             Dictionary containing hotel data or None if not found
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("SELECT * FROM hotels WHERE hotel_id = ?", (hotel_id,))
#                 row = cursor.fetchone()
#                 return dict(row) if row else None
#         except Exception as e:
#             logger.error(f"Failed to retrieve hotel {hotel_id}: {e}")
#             return None
    
#     def get_hotels_by_city(self, city: str) -> List[Dict[str, Any]]:
#         """
#         Retrieve all hotels in a city.
        
#         Args:
#             city: City name
            
#         Returns:
#             List of hotel dictionaries
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("SELECT * FROM hotels WHERE city = ?", (city,))
#                 return [dict(row) for row in cursor.fetchall()]
#         except Exception as e:
#             logger.error(f"Failed to retrieve hotels for city {city}: {e}")
#             return []
    
#     def get_hotel_amenities(self, hotel_id: str) -> List[str]:
#         """
#         Get all amenities for a hotel.
        
#         Args:
#             hotel_id: Hotel identifier
            
#         Returns:
#             List of amenity names
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     SELECT a.name
#                     FROM amenities a
#                     JOIN hotel_amenities ha ON a.amenity_id = ha.amenity_id
#                     WHERE ha.hotel_id = ? AND ha.is_available = TRUE
#                 """, (hotel_id,))
#                 return [row['name'] for row in cursor.fetchall()]
#         except Exception as e:
#             logger.error(f"Failed to retrieve amenities for hotel {hotel_id}: {e}")
#             return []
    
#     def get_hotel_reviews(self, hotel_id: str) -> List[Dict[str, Any]]:
#         """
#         Get all reviews for a hotel.
        
#         Args:
#             hotel_id: Hotel identifier
            
#         Returns:
#             List of review dictionaries
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     SELECT * FROM reviews WHERE hotel_id = ?
#                     ORDER BY review_date DESC
#                 """, (hotel_id,))
#                 return [dict(row) for row in cursor.fetchall()]
#         except Exception as e:
#             logger.error(f"Failed to retrieve reviews for hotel {hotel_id}: {e}")
#             return []
    
#     def get_hotel_attractions(self, hotel_id: str) -> List[Dict[str, Any]]:
#         """
#         Get all nearby attractions for a hotel.
        
#         Args:
#             hotel_id: Hotel identifier
            
#         Returns:
#             List of attraction dictionaries with distance
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("""
#                     SELECT a.*, ha.distance_km
#                     FROM local_attractions a
#                     JOIN hotel_attractions ha ON a.attraction_id = ha.attraction_id
#                     WHERE ha.hotel_id = ?
#                     ORDER BY ha.distance_km
#                 """, (hotel_id,))
#                 return [dict(row) for row in cursor.fetchall()]
#         except Exception as e:
#             logger.error(f"Failed to retrieve attractions for hotel {hotel_id}: {e}")
#             return []
    
#     def search_hotels(self, filters: Dict[str, Any]) -> List[Dict[str, Any]]:
#         """
#         Search hotels with multiple filters.
        
#         Args:
#             filters: Dictionary of filter criteria (city, state, category, min_rating, etc.)
            
#         Returns:
#             List of matching hotel dictionaries
#         """
#         try:
#             query = "SELECT * FROM hotels WHERE 1=1"
#             params = []
            
#             if 'city' in filters:
#                 query += " AND city = ?"
#                 params.append(filters['city'])
            
#             if 'state' in filters:
#                 query += " AND state = ?"
#                 params.append(filters['state'])
            
#             if 'category' in filters:
#                 query += " AND category = ?"
#                 params.append(filters['category'])
            
#             if 'min_rating' in filters:
#                 query += " AND star_rating >= ?"
#                 params.append(filters['min_rating'])
            
#             if 'brand' in filters:
#                 query += " AND brand LIKE ?"
#                 params.append(f"%{filters['brand']}%")
            
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute(query, params)
#                 return [dict(row) for row in cursor.fetchall()]
#         except Exception as e:
#             logger.error(f"Failed to search hotels: {e}")
#             return []
    
#     def get_all_hotels(self) -> List[Dict[str, Any]]:
#         """
#         Retrieve all hotels from database.
        
#         Returns:
#             List of all hotel dictionaries
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
#                 cursor.execute("SELECT * FROM hotels")
#                 return [dict(row) for row in cursor.fetchall()]
#         except Exception as e:
#             logger.error(f"Failed to retrieve all hotels: {e}")
#             return []
    
#     def get_statistics(self) -> Dict[str, int]:
#         """
#         Get database statistics.
        
#         Returns:
#             Dictionary containing counts of various entities
#         """
#         try:
#             with self.get_connection() as conn:
#                 cursor = conn.cursor()
                
#                 stats = {}
#                 cursor.execute("SELECT COUNT(*) as count FROM hotels")
#                 stats['total_hotels'] = cursor.fetchone()['count']
                
#                 cursor.execute("SELECT COUNT(*) as count FROM local_attractions")
#                 stats['total_attractions'] = cursor.fetchone()['count']
                
#                 cursor.execute("SELECT COUNT(*) as count FROM reviews")
#                 stats['total_reviews'] = cursor.fetchone()['count']
                
#                 cursor.execute("SELECT COUNT(*) as count FROM hotel_images")
#                 stats['total_images'] = cursor.fetchone()['count']
                
#                 cursor.execute("SELECT COUNT(DISTINCT city) as count FROM hotels")
#                 stats['cities_covered'] = cursor.fetchone()['count']
                
#                 cursor.execute("SELECT COUNT(DISTINCT state) as count FROM hotels")
#                 stats['states_covered'] = cursor.fetchone()['count']
                
#                 return stats
#         except Exception as e:
#             logger.error(f"Failed to retrieve statistics: {e}")
#             return {}

"""
SQLite database manager for Marriott Hotel AgenticAI System.
Handles schema creation, CRUD operations, and data persistence.
"""

import sqlite3
import time

from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
from datetime import datetime

from config.settings import SQLITE_DB_PATH
from utils.logger import setup_logger
from utils.validators import (
    validate_hotel_data,
    validate_attraction_data
)

logger = setup_logger(__name__)


class SQLiteManager:
    """Manages SQLite database operations."""

    RETRY_COUNT = 3
    RETRY_DELAY = 0.5

    def __init__(self, db_path: Path = SQLITE_DB_PATH):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        logger.info(f"SQLite database path: {self.db_path}")

        self._initialize_database()
        self.migrate_schema()  # ✅ Add this line

    def _initialize_database(self):
        """Initialize SQLite optimizations."""

        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA temp_store=MEMORY")
            cursor.execute("PRAGMA cache_size=-64000")
            cursor.execute("PRAGMA foreign_keys=ON")
            cursor.execute("PRAGMA busy_timeout=30000")

        logger.info("SQLite optimizations enabled")

    @contextmanager
    def get_connection(self):
        """
        Thread-safe SQLite connection manager.
        """

        conn = None

        for attempt in range(self.RETRY_COUNT):
            try:
                conn = sqlite3.connect(
                    self.db_path,
                    timeout=30,
                    check_same_thread=False
                )

                conn.row_factory = sqlite3.Row

                yield conn

                conn.commit()
                return

            except sqlite3.OperationalError as e:
                if "locked" in str(e).lower():
                    logger.warning(
                        f"Database locked. Retry {attempt + 1}/{self.RETRY_COUNT}"
                    )
                    time.sleep(self.RETRY_DELAY)
                    continue

                logger.error(f"Database operational error: {e}")
                raise

            except Exception as e:
                if conn:
                    conn.rollback()

                logger.error(f"Database error: {e}")
                raise

            finally:
                if conn:
                    conn.close()

    def get_statistics(self) -> Dict[str, int]:

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                stats = {}

                tables = {
                    'total_hotels': 'hotels',
                    'total_reviews': 'reviews',
                    'total_images': 'hotel_images',
                    'total_attractions': 'local_attractions'
                }

                for key, table in tables.items():
                    cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
                    stats[key] = cursor.fetchone()['count']

                cursor.execute(
                    "SELECT COUNT(DISTINCT city) as count FROM hotels"
                )
                stats['cities_covered'] = cursor.fetchone()['count']

                cursor.execute(
                    "SELECT COUNT(DISTINCT state) as count FROM hotels"
                )
                stats['states_covered'] = cursor.fetchone()['count']

                return stats

        except Exception as e:
            logger.error(f"Failed to retrieve statistics: {e}")
            return {}
        
    def migrate_schema(self):
            """Add missing columns safely to existing DB."""
            try:
                with self.get_connection() as conn:
                    cursor = conn.cursor()

                    # Check if column exists
                    cursor.execute("PRAGMA table_info(hotels)")
                    columns = [col["name"] for col in cursor.fetchall()]

                    if "review_summary" not in columns:
                        cursor.execute("ALTER TABLE hotels ADD COLUMN review_summary TEXT")
                        logger.info("✅ Added missing column: review_summary")
                    else:
                        logger.info("Column review_summary already exists")
                        
                    if "attraction_summary" not in columns:
                        cursor.execute("ALTER TABLE hotels ADD COLUMN attraction_summary TEXT")
                        logger.info("✅ Added missing column: attraction_summary")
                    else:
                        logger.info("Column attraction_summary already exists")

            except Exception as e:
                logger.error(f"Migration failed: {e}")
                raise
    def create_schema(self):
        """Create database schema."""

        logger.info("Creating database schema...")

        with self.get_connection() as conn:
            cursor = conn.cursor()

            # HOTELS
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotels (
                    hotel_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    brand TEXT,
                    address TEXT,
                    city TEXT,
                    state TEXT,
                    country TEXT DEFAULT 'India',
                    postal_code TEXT,
                    latitude REAL,
                    longitude REAL,
                    review_summary TEXT,
                    star_rating INTEGER,
                    category TEXT,
                    phone TEXT,
                    email TEXT,
                    website TEXT,
                    description TEXT,
                    attraction_summary TEXT,
                    check_in_time TEXT,
                    check_out_time TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # AMENITIES
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS amenities (
                    amenity_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL UNIQUE,
                    category TEXT,
                    icon_url TEXT
                )
            """)

            # HOTEL AMENITIES
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotel_amenities (
                    hotel_id TEXT,
                    amenity_id TEXT,
                    is_available BOOLEAN DEFAULT TRUE,
                    PRIMARY KEY (hotel_id, amenity_id),
                    FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
                    FOREIGN KEY (amenity_id) REFERENCES amenities(amenity_id) ON DELETE CASCADE
                )
            """)

            # IMAGES
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotel_images (
                    image_id TEXT PRIMARY KEY,
                    hotel_id TEXT,
                    url TEXT NOT NULL,
                    image_type TEXT,
                    caption TEXT,
                    display_order INTEGER,
                    FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE
                )
            """)

            # REVIEWS
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reviews (
                    review_id TEXT PRIMARY KEY,
                    hotel_id TEXT,
                    rating REAL,
                    review_text TEXT,
                    reviewer_name TEXT,
                    review_date DATE,
                    source TEXT,
                    FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE
                )
            """)

            # ATTRACTIONS
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS local_attractions (
                    attraction_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT,
                    address TEXT,
                    latitude REAL,
                    longitude REAL,
                    rating REAL,
                    description TEXT,
                    image_url TEXT,
                    source TEXT
                )
            """)

            # HOTEL ATTRACTIONS
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS hotel_attractions (
                    hotel_id TEXT,
                    attraction_id TEXT,
                    distance_km REAL,
                    PRIMARY KEY (hotel_id, attraction_id),
                    FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id) ON DELETE CASCADE,
                    FOREIGN KEY (attraction_id) REFERENCES local_attractions(attraction_id) ON DELETE CASCADE
                )
            """)

            # FULL TEXT SEARCH
            cursor.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS hotels_fts
                USING fts5(
                    hotel_id,
                    name,
                    description,
                    city,
                    state,
                    brand,
                    category,
                    review_summary,
                    attraction_summary
                )
            """)

            # INDEXES
            indexes = [
                "CREATE INDEX IF NOT EXISTS idx_hotels_city ON hotels(city)",
                "CREATE INDEX IF NOT EXISTS idx_hotels_state ON hotels(state)",
                "CREATE INDEX IF NOT EXISTS idx_hotels_brand ON hotels(brand)",
                "CREATE INDEX IF NOT EXISTS idx_hotels_category ON hotels(category)",
                "CREATE INDEX IF NOT EXISTS idx_hotels_rating ON hotels(star_rating)",
                "CREATE INDEX IF NOT EXISTS idx_reviews_hotel ON reviews(hotel_id)",
                "CREATE INDEX IF NOT EXISTS idx_images_hotel ON hotel_images(hotel_id)",
                "CREATE INDEX IF NOT EXISTS idx_attr_category ON local_attractions(category)",
                "CREATE INDEX IF NOT EXISTS idx_hotel_attr_hotel ON hotel_attractions(hotel_id)",
                "CREATE INDEX IF NOT EXISTS idx_hotel_attr_attr ON hotel_attractions(attraction_id)"
            ]

            for idx in indexes:
                cursor.execute(idx)

        logger.info("Database schema created successfully")

   
    def insert_hotel(self, hotel_data: Dict[str, Any]) -> bool:

        if not validate_hotel_data(hotel_data):
            logger.error(
                f"Invalid hotel data: {hotel_data.get('name', 'Unknown')}"
            )
            return False

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                # ✅ Safely handle None values for numeric fields
                latitude = hotel_data.get('latitude')
                longitude = hotel_data.get('longitude')
                star_rating = hotel_data.get('star_rating')
                
                # Convert None to NULL-compatible values
                if latitude is not None:
                    latitude = float(latitude)
                if longitude is not None:
                    longitude = float(longitude)
                if star_rating is not None:
                    star_rating = int(star_rating)

                cursor.execute("""
                INSERT OR REPLACE INTO hotels (
                    hotel_id, name, brand, address, city, state, country,
                    postal_code, latitude, longitude, star_rating, category,
                    phone, email, website, description, review_summary,
                    check_in_time, check_out_time, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    hotel_data['hotel_id'],
                    hotel_data['name'],
                    hotel_data.get('brand'),
                    hotel_data.get('address'),
                    hotel_data.get('city'),
                    hotel_data.get('state'),
                    hotel_data.get('country', 'India'),
                    hotel_data.get('postal_code'),
                    latitude,  # ✅ Use sanitized value
                    longitude,  # ✅ Use sanitized value
                    star_rating,  # ✅ Use sanitized value
                    hotel_data.get('category'),
                    hotel_data.get('phone'),
                    hotel_data.get('email'),
                    hotel_data.get('website'),
                    hotel_data.get('description'),
                    hotel_data.get('review_summary'),
                    hotel_data.get('check_in_time'),
                    hotel_data.get('check_out_time'),
                    datetime.now().isoformat()
                ))

                self._update_fts(cursor, hotel_data)

                return True

        except Exception as e:
            logger.error(
                f"Failed to insert hotel {hotel_data.get('name')}: {e}"
            )
            return False
    def _update_fts(self, cursor, hotel_data):

        cursor.execute("""
            INSERT OR REPLACE INTO hotels_fts (
                hotel_id,
                name,
                description,
                city,
                state,
                brand,
                category,
                review_summary,
                attraction_summary
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            hotel_data['hotel_id'],
            hotel_data.get('name', ''),
            hotel_data.get('description', ''),
            hotel_data.get('city', ''),
            hotel_data.get('state', ''),
            hotel_data.get('brand', ''),
            hotel_data.get('category', ''),
            hotel_data.get('review_summary', ''),
            hotel_data.get('attraction_summary', '')
        ))

    def get_hotel(self, hotel_id: str) -> Optional[Dict[str, Any]]:

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute(
                    "SELECT * FROM hotels WHERE hotel_id = ?",
                    (hotel_id,)
                )

                row = cursor.fetchone()

                return dict(row) if row else None

        except Exception as e:
            logger.error(f"Failed to retrieve hotel {hotel_id}: {e}")
            return None

    def get_hotel_amenities(self, hotel_id: str) -> List[str]:

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT a.name
                    FROM amenities a
                    JOIN hotel_amenities ha
                    ON a.amenity_id = ha.amenity_id
                    WHERE ha.hotel_id = ?
                    AND ha.is_available = TRUE
                """, (hotel_id,))

                return [row['name'] for row in cursor.fetchall()]

        except Exception as e:
            logger.error(
                f"Failed to retrieve amenities for hotel {hotel_id}: {e}"
            )
            return []

    def get_hotel_attractions(
        self,
        hotel_id: str
    ) -> List[Dict[str, Any]]:

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT a.*, ha.distance_km
                    FROM local_attractions a
                    JOIN hotel_attractions ha
                    ON a.attraction_id = ha.attraction_id
                    WHERE ha.hotel_id = ?
                    ORDER BY ha.distance_km ASC
                """, (hotel_id,))

                return [dict(row) for row in cursor.fetchall()]

        except Exception as e:
            logger.error(
                f"Failed to retrieve attractions for hotel {hotel_id}: {e}"
            )
            return []

    def insert_amenity(
    self,
    amenity_id: str,
    name: str,
    category: Optional[str] = None,
    icon_url: Optional[str] = None
) -> bool:
        """
        Insert an amenity record.
        
        Args:
            amenity_id: Unique amenity identifier
            name: Amenity name
            category: Amenity category
            icon_url: URL to amenity icon
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT OR IGNORE INTO amenities (
                        amenity_id,
                        name,
                        category,
                        icon_url
                    )
                    VALUES (?, ?, ?, ?)
                """, (amenity_id, name, category, icon_url))
                
                return True
                
        except Exception as e:
            logger.error(f"Failed to insert amenity {name}: {e}")
            return False

def link_hotel_amenity(
    self,
    hotel_id: str,
    amenity_id: str,
    is_available: bool = True
) -> bool:
    """
    Link a hotel to an amenity.
    
    Args:
        hotel_id: Hotel identifier
        amenity_id: Amenity identifier
        is_available: Whether amenity is currently available
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO hotel_amenities (
                    hotel_id,
                    amenity_id,
                    is_available
                )
                VALUES (?, ?, ?)
            """, (hotel_id, amenity_id, is_available))
            
            return True
            
    except Exception as e:
        logger.error(
            f"Failed to link hotel {hotel_id} to amenity {amenity_id}: {e}"
        )
        return False

def insert_hotel_image(
    self,
    image_data: Dict[str, Any]
) -> bool:
    """
    Insert a hotel image record.
    
    Args:
        image_data: Dictionary containing image information
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO hotel_images (
                    image_id,
                    hotel_id,
                    url,
                    image_type,
                    caption,
                    display_order
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                image_data['image_id'],
                image_data['hotel_id'],
                image_data['url'],
                image_data.get('image_type'),
                image_data.get('caption'),
                image_data.get('display_order', 0)
            ))
            
            return True
            
    except Exception as e:
        logger.error(f"Failed to insert image: {e}")
        return False

def insert_review(
    self,
    review_data: Dict[str, Any]
) -> bool:
    """
    Insert a review record.
    
    Args:
        review_data: Dictionary containing review information
        
    Returns:
        True if successful, False otherwise
    """
    try:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO reviews (
                    review_id,
                    hotel_id,
                    rating,
                    review_text,
                    reviewer_name,
                    review_date,
                    source
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                review_data['review_id'],
                review_data['hotel_id'],
                review_data.get('rating'),
                review_data.get('review_text'),
                review_data.get('reviewer_name'),
                review_data.get('review_date'),
                review_data.get('source')
            ))
            
            return True
            
    except Exception as e:
        logger.error(f"Failed to insert review: {e}")
        return False

def insert_attraction(
    self,
    attraction_data: Dict[str, Any]
) -> bool:
    """
    Insert an attraction record.
    
    Args:
        attraction_data: Dictionary containing attraction information
        
    Returns:
        True if successful, False otherwise
    """
    if not validate_attraction_data(attraction_data):
        logger.error(
            f"Invalid attraction data: {attraction_data.get('name', 'Unknown')}"
        )
        return False
    
    try:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT OR REPLACE INTO local_attractions (
                    attraction_id,
                    name,
                    category,
                    address,
                    latitude,
                    longitude,
                    rating,
                    description,
                    image_url,
                    source
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                attraction_data['attraction_id'],
                attraction_data['name'],
                attraction_data.get('category'),
                attraction_data.get('address'),
                attraction_data['latitude'],
                attraction_data['longitude'],
                attraction_data.get('rating'),
                attraction_data.get('description'),
                attraction_data.get('image_url'),
                attraction_data.get('source')
            ))
            
            logger.debug(f"Inserted attraction: {attraction_data['name']}")
            return True
            
    except Exception as e:
        logger.error(
            f"Failed to insert attraction {attraction_data.get('name')}: {e}"
        )
        return False

def get_hotels_by_city(
    self,
    city: str
) -> List[Dict[str, Any]]:
    """
    Retrieve all hotels in a city.
    
    Args:
        city: City name
        
    Returns:
        List of hotel dictionaries
    """
    try:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute(
                "SELECT * FROM hotels WHERE city = ?",
                (city,)
            )
            
            return [dict(row) for row in cursor.fetchall()]
            
    except Exception as e:
        logger.error(f"Failed to retrieve hotels for city {city}: {e}")
        return []

def get_hotel_reviews(
    self,
    hotel_id: str
) -> List[Dict[str, Any]]:
    """
    Get all reviews for a hotel.
    
    Args:
        hotel_id: Hotel identifier
        
    Returns:
        List of review dictionaries
    """
    try:
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM reviews
                WHERE hotel_id = ?
                ORDER BY review_date DESC
            """, (hotel_id,))
            
            return [dict(row) for row in cursor.fetchall()]
            
    except Exception as e:
        logger.error(
            f"Failed to retrieve reviews for hotel {hotel_id}: {e}"
        )
        return []

    def link_hotel_attraction(
    self,
    hotel_id: str,
    attraction_id: str,
    distance_km: float
) -> bool:
        """
        Link a hotel to a nearby attraction.
        
        Args:
            hotel_id: Hotel identifier
            attraction_id: Attraction identifier
            distance_km: Distance in kilometers
            
        Returns:
            True if successful, False otherwise
        """
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    INSERT OR REPLACE INTO hotel_attractions (
                        hotel_id,
                        attraction_id,
                        distance_km
                    )
                    VALUES (?, ?, ?)
                """, (hotel_id, attraction_id, distance_km))
                
                return True
                
        except Exception as e:
            logger.error(
                f"Failed to link hotel {hotel_id} to attraction {attraction_id}: {e}"
            )
            return False
        
    def search_hotels(
    self,
    filters: Dict[str, Any]
) -> List[Dict[str, Any]]:

        try:
            query = "SELECT * FROM hotels WHERE 1=1"
            params = []

            if filters.get('city'):
                query += " AND city = ?"
                params.append(filters['city'])

            if filters.get('state'):
                query += " AND state = ?"
                params.append(filters['state'])

            if filters.get('category'):
                query += " AND category = ?"
                params.append(filters['category'])

            if filters.get('brand'):
                query += " AND brand LIKE ?"
                params.append(f"%{filters['brand']}%")

            if filters.get('min_rating'):
                # ✅ Add NULL check to prevent comparison errors
                query += " AND star_rating IS NOT NULL AND star_rating >= ?"
                params.append(filters['min_rating'])

            query += " LIMIT 500"

            with self.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute(query, params)

                return [dict(row) for row in cursor.fetchall()]

        except Exception as e:
            logger.error(f"Failed to search hotels: {e}")
            return []
    def keyword_search(
        self,
        query: str,
        limit: int = 20
    ) -> List[Dict[str, Any]]:
        """
        FTS5-powered keyword search.
        """

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("""
                    SELECT h.*
                    FROM hotels_fts f
                    JOIN hotels h
                    ON f.hotel_id = h.hotel_id
                    WHERE hotels_fts MATCH ?
                    LIMIT ?
                """, (query, limit))

                return [dict(row) for row in cursor.fetchall()]

        except Exception as e:
            logger.error(f"Keyword search failed: {e}")
            return []

    def get_all_hotels(self) -> List[Dict[str, Any]]:

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                cursor.execute("SELECT * FROM hotels")

                return [dict(row) for row in cursor.fetchall()]

        except Exception as e:
            logger.error(f"Failed to retrieve all hotels: {e}")
            return []

    def get_statistics(self) -> Dict[str, int]:

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                stats = {}

                tables = {
                    'total_hotels': 'hotels',
                    'total_reviews': 'reviews',
                    'total_images': 'hotel_images',
                    'total_attractions': 'local_attractions'
                }

                for key, table in tables.items():
                    cursor.execute(f"SELECT COUNT(*) as count FROM {table}")
                    stats[key] = cursor.fetchone()['count']

                cursor.execute(
                    "SELECT COUNT(DISTINCT city) as count FROM hotels"
                )
                stats['cities_covered'] = cursor.fetchone()['count']

                cursor.execute(
                    "SELECT COUNT(DISTINCT state) as count FROM hotels"
                )
                stats['states_covered'] = cursor.fetchone()['count']

                return stats

        except Exception as e:
            logger.error(f"Failed to retrieve statistics: {e}")
            return {}
    
    def migrate_schema(self):
        """Add missing columns safely to existing DB."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                # Check if column exists
                cursor.execute("PRAGMA table_info(hotels)")
                columns = [col["name"] for col in cursor.fetchall()]

                if "review_summary" not in columns:
                    cursor.execute("ALTER TABLE hotels ADD COLUMN review_summary TEXT")
                    logger.info("✅ Added missing column: review_summary")
                else:
                    logger.info("Column review_summary already exists")
                    
                if "attraction_summary" not in columns:
                    cursor.execute("ALTER TABLE hotels ADD COLUMN attraction_summary TEXT")
                    logger.info("✅ Added missing column: attraction_summary")
                else:
                    logger.info("Column attraction_summary already exists")

        except Exception as e:
            logger.error(f"Migration failed: {e}")
            raise