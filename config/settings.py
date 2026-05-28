"""
Configuration settings for Marriott Hotel AgenticAI System.
Loads environment variables and provides centralized configuration.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Google Places API Configuration
GOOGLE_PLACES_API_KEY = os.getenv('GOOGLE_PLACES_API_KEY', '')
if not GOOGLE_PLACES_API_KEY:
    raise ValueError("GOOGLE_PLACES_API_KEY must be set in .env file")

# Scraping Configuration
MAX_REVIEWS_PER_HOTEL = int(os.getenv('MAX_REVIEWS_PER_HOTEL', 5))
REQUEST_DELAY_SECONDS = int(os.getenv('REQUEST_DELAY_SECONDS', 2))
MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
RETRY_BACKOFF_FACTOR = int(os.getenv('RETRY_BACKOFF_FACTOR', 2))

# Database Paths
SQLITE_DB_PATH = BASE_DIR / os.getenv('SQLITE_DB_PATH', 'data/marriott_hotels.db')
CHROMA_DB_PATH = BASE_DIR / os.getenv('CHROMA_DB_PATH', 'data/chroma_embeddings')

# Embedding Configuration
EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
EMBEDDING_DIMENSION = int(os.getenv('EMBEDDING_DIMENSION', 384))

# Search Configuration
ATTRACTION_RADIUS_KM = float(os.getenv('ATTRACTION_RADIUS_KM', 5.0))
ATTRACTION_RADIUS_METERS = ATTRACTION_RADIUS_KM * 1000
DEFAULT_SEARCH_RESULTS = int(os.getenv('DEFAULT_SEARCH_RESULTS', 10))

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = BASE_DIR / os.getenv('LOG_FILE', 'logs/marriott_scraper.log')

# Data Directories
RAW_DATA_DIR = BASE_DIR / 'data' / 'raw'
PROCESSED_DATA_DIR = BASE_DIR / 'data' / 'processed'

# Ensure directories exist
for directory in [RAW_DATA_DIR, PROCESSED_DATA_DIR, LOG_FILE.parent, SQLITE_DB_PATH.parent, CHROMA_DB_PATH.parent]:
    directory.mkdir(parents=True, exist_ok=True)

# Marriott Brand Keywords for Discovery
MARRIOTT_BRANDS = [
    'Marriott',
    'JW Marriott',
    'Courtyard by Marriott',
    'Fairfield by Marriott',
    'Renaissance',
    'The Ritz-Carlton',
    'W Hotels',
    'Le Méridien',
    'Westin',
    'Sheraton',
    'Four Points by Sheraton',
    'Aloft',
    'Element'
]

# Google Places Attraction Categories
ATTRACTION_CATEGORIES = [
    'tourist_attraction',
    'museum',
    'park',
    'shopping_mall',
    'restaurant',
    'point_of_interest'
]

# User Agent for Web Scraping
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# Request Headers
DEFAULT_HEADERS = {
    'User-Agent': USER_AGENT,
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Accept-Encoding': 'gzip, deflate, br',
    'Connection': 'keep-alive',
    'Upgrade-Insecure-Requests': '1'
}