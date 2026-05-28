"""
Main orchestration script for Marriott Hotel AgenticAI System.
Provides CLI interface for all operations.
"""
import argparse
import sys
from pathlib import Path
from typing import Optional
from tqdm import tqdm

# Database managers
from database.sqlite_manager import SQLiteManager
from database.chroma_manager import ChromaManager
from database.init_database import initialize_databases

# Scrapers
from scrapers.google_places import GooglePlacesScraper
from scrapers.marriott_scraper import MarriottScraper
from scrapers.review_scraper import ReviewScraper
from scrapers.attraction_scraper import AttractionScraper

# Processors
from processors.data_normalizer import DataNormalizer
from processors.embedding_generator import EmbeddingGenerator
from processors.batch_processor import BatchProcessor

# Search
from search.semantic_search import SemanticSearch
from search.hybrid_search import HybridSearch

# Config
from config.indian_cities import INDIAN_CITIES
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MarriottAgenticAI:
    """Main orchestrator for the Marriott Hotel AgenticAI system."""
    
    def __init__(self):
        """Initialize the system."""
        logger.info("Initializing Marriott AgenticAI System...")
        
        # Initialize databases
        self.sqlite, self.chroma = initialize_databases()
        
        # Initialize scrapers
        self.google_scraper = GooglePlacesScraper()
        self.marriott_scraper = MarriottScraper()
        self.review_scraper = ReviewScraper(self.google_scraper)
        self.attraction_scraper = AttractionScraper(self.google_scraper)
        
        # Initialize processors
        self.normalizer = DataNormalizer()
        self.embedder = EmbeddingGenerator()
        self.batch_processor = BatchProcessor(
            self.sqlite,
            self.chroma,
            self.normalizer,
            self.embedder
        )
        
        # Initialize search
        self.semantic_search = SemanticSearch(self.chroma, self.sqlite, self.embedder)
        self.hybrid_search = HybridSearch(self.semantic_search, self.sqlite)
        
        logger.info("System initialized successfully")
    
    def discover_hotels(self, limit: Optional[int] = None):
        """
        Discover Marriott hotels across India.
        
        Args:
            limit: Optional limit on number of cities to search
        """
        logger.info("Starting hotel discovery...")
        
        cities = INDIAN_CITIES[:limit] if limit else INDIAN_CITIES
        logger.info(f"Searching in {len(cities)} cities")
        
        # Discover hotels
        hotels = self.google_scraper.discover_hotels_across_india(cities)
        
        logger.info(f"Discovered {len(hotels)} hotels")
        logger.info("Hotel discovery complete!")
        
        return hotels
    
    def scrape_hotel_details(self):
        """Scrape detailed information for discovered hotels."""
        logger.info("Starting hotel details scraping...")
        
        # Load discovered hotels
        raw_hotels = self.normalizer.load_raw_data('discovered_hotels.json')
        if not raw_hotels:
            logger.error("No discovered hotels found. Run 'discover' first.")
            return
        
        detailed_info_map = {}
        
        for hotel in tqdm(raw_hotels, desc="Scraping hotel details"):
            try:
                name = hotel.get('name')
                city = hotel.get('city')
                place_id = hotel.get('place_id')
                
                if not name or not city:
                    continue
                
                # Scrape Marriott.com for details
                details = self.marriott_scraper.scrape_hotel_details(name, city)
                if details:
                    detailed_info_map[place_id] = details
                
            except Exception as e:
                logger.error(f"Failed to scrape details for {hotel.get('name')}: {e}")
                continue
        
        # Save detailed info
        self.normalizer.save_normalized_data(detailed_info_map, 'hotel_details.json')
        
        logger.info(f"Scraped details for {len(detailed_info_map)} hotels")
        logger.info("Hotel details scraping complete!")
    
    def collect_reviews_and_attractions(self):
        """Collect reviews and nearby attractions for all hotels."""
        logger.info("Starting reviews and attractions collection...")
        
        # Load discovered hotels
        raw_hotels = self.normalizer.load_raw_data('discovered_hotels.json')
        if not raw_hotels:
            logger.error("No discovered hotels found. Run 'discover' first.")
            return
        
        # IMPORTANT CHANGE
        raw_hotels = raw_hotels[:25]

        all_reviews = {}
        all_attractions = []
        all_mappings = []
        
        for hotel in tqdm(raw_hotels, desc="Collecting reviews & attractions"):
            try:
                place_id = hotel.get('place_id')
                hotel_id = f"hotel_{place_id}"
                latitude = hotel.get('latitude')
                longitude = hotel.get('longitude')
                
                if not all([place_id, latitude, longitude]):
                    continue
                
                # Get reviews
                reviews = self.review_scraper.get_reviews_for_hotel(place_id, hotel_id)
                if reviews:
                    all_reviews[hotel_id] = reviews
                
                # Get nearby attractions
                attractions, mappings = self.attraction_scraper.find_attractions_near_hotel(
                    hotel_id,
                    latitude,
                    longitude
                )
                all_attractions.extend(attractions)
                all_mappings.extend(mappings)
                
            except Exception as e:
                logger.error(f"Failed to collect data for {hotel.get('name')}: {e}")
                continue
        
        # Save data
        self.normalizer.save_normalized_data(all_reviews, 'hotel_reviews.json')
        self.normalizer.save_normalized_data(all_attractions, 'attractions.json')
        self.normalizer.save_normalized_data(all_mappings, 'hotel_attraction_mappings.json')
        
        logger.info(f"Collected reviews for {len(all_reviews)} hotels")
        logger.info(f"Found {len(all_attractions)} attractions")
        logger.info("Reviews and attractions collection complete!")
    
    def process_and_store_data(self):
        """Process and store all collected data in databases."""
        logger.info("Starting data processing and storage...")
        
        # Load all data
        raw_hotels = self.normalizer.load_raw_data('discovered_hotels.json')
        detailed_info = self.normalizer.load_raw_data('hotel_details.json') or {}
        reviews_data = self.normalizer.load_raw_data('hotel_reviews.json') or {}
        attractions_data = self.normalizer.load_raw_data('attractions.json') or []
        mappings_data = self.normalizer.load_raw_data('hotel_attraction_mappings.json') or []
        
        if not raw_hotels:
            logger.error("No hotel data found. Run discovery and scraping first.")
            return
        
        # Process and store hotels
        logger.info("Processing hotels...")
        hotel_success, hotel_failed = self.batch_processor.process_and_store_hotels(
            raw_hotels,
            detailed_info
        )
        
        # Build amenities map from detailed info
        amenities_map = {}
        for place_id, details in detailed_info.items():
            hotel_id = f"hotel_{place_id}"
            amenities_map[hotel_id] = details.get('amenities', [])
        
        # Process and store amenities
        if amenities_map:
            logger.info("Processing amenities...")
            self.batch_processor.process_and_store_amenities(amenities_map)
        
        # Process and store reviews
        if reviews_data:
            logger.info("Processing reviews...")
            self.batch_processor.process_and_store_reviews(reviews_data)
        
        # Process and store attractions
        if attractions_data:
            logger.info("Processing attractions...")
            self.batch_processor.process_and_store_attractions(
                attractions_data,
                mappings_data
            )
        
        logger.info("Data processing and storage complete!")
        
        # Print statistics
        stats = self.sqlite.get_statistics()
        logger.info(f"Database Statistics:")
        logger.info(f"  Total Hotels: {stats.get('total_hotels', 0)}")
        logger.info(f"  Total Attractions: {stats.get('total_attractions', 0)}")
        logger.info(f"  Total Reviews: {stats.get('total_reviews', 0)}")
        logger.info(f"  Cities Covered: {stats.get('cities_covered', 0)}")
        logger.info(f"  States Covered: {stats.get('states_covered', 0)}")
    
    def generate_embeddings(self):
        """Generate and store embeddings for all hotels."""
        logger.info("Starting embedding generation...")
        
        # Get all hotels from database
        hotels = self.sqlite.get_all_hotels()
        if not hotels:
            logger.error("No hotels found in database. Run data processing first.")
            return
        
        # Generate and store embeddings
        success, failed = self.batch_processor.generate_and_store_embeddings(hotels)
        
        logger.info(f"Embedding generation complete!")
        logger.info(f"  Successful: {success}")
        logger.info(f"  Failed: {failed}")
        logger.info(f"  Total embeddings in ChromaDB: {self.chroma.get_collection_count()}")
    
    def search_hotels(self, query: str, method: str = 'hybrid', n_results: int = 10):
        """
        Search for hotels using specified method.
        
        Args:
            query: Search query
            method: Search method ('semantic', 'hybrid')
            n_results: Number of results to return
        """
        logger.info(f"Searching hotels: '{query}' (method: {method})")
        
        # Perform search
        if method == 'semantic':
            results = self.semantic_search.search(query, n_results)
        else:  # hybrid
            results = self.hybrid_search.search(query, n_results)
        
        # Display results
        if not results:
            print("\nNo results found.")
            return
        
        print(f"\n{'='*80}")
        print(f"Search Results for: '{query}'")
        print(f"{'='*80}\n")
        
        for i, result in enumerate(results, 1):
            hotel = result['hotel']
            print(f"{i}. {hotel['name']}")
            print(f"   Location: {hotel.get('city', 'N/A')}, {hotel.get('state', 'N/A')}")
            print(f"   Brand: {hotel.get('brand', 'N/A')}")
            print(f"   Category: {hotel.get('category', 'N/A')}")
            print(f"   Rating: {hotel.get('star_rating', 'N/A')} stars")
            
            if method == 'hybrid':
                print(f"   Combined Score: {result.get('combined_score', 0):.4f}")
                print(f"   (Semantic: {result.get('semantic_score', 0):.4f}, Keyword: {result.get('keyword_score', 0):.4f})")
            else:
                print(f"   Similarity Score: {result.get('similarity_score', 0):.4f}")
            
            # Show amenities
            amenities = result.get('amenities', [])
            if amenities:
                print(f"   Amenities: {', '.join(amenities[:5])}")
                if len(amenities) > 5:
                    print(f"              ... and {len(amenities) - 5} more")
            
            # Show nearby attractions
            attractions = result.get('nearby_attractions', [])
            if attractions:
                print(f"   Nearby Attractions:")
                for attr in attractions[:3]:
                    print(f"      - {attr.get('name')} ({attr.get('distance_km', 0):.1f} km)")
            
            print()
        
        print(f"{'='*80}\n")


def main():
    """Main entry point for CLI."""
    parser = argparse.ArgumentParser(
        description='Marriott Hotel Booking & Cancellation AgenticAI System',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py discover --limit 10          # Discover hotels in 10 cities
  python main.py scrape                       # Scrape hotel details
  python main.py attractions                  # Collect reviews and attractions
  python main.py process                      # Process and store data
  python main.py embed                        # Generate embeddings
  python main.py search "luxury hotels in Goa"
  python main.py search "hotels near beaches" --method semantic
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Discover command
    discover_parser = subparsers.add_parser('discover', help='Discover Marriott hotels')
    discover_parser.add_argument('--limit', type=int, help='Limit number of cities to search')
    
    # Scrape command
    subparsers.add_parser('scrape', help='Scrape hotel details from Marriott.com')
    
    # Attractions command
    subparsers.add_parser('attractions', help='Collect reviews and nearby attractions')
    
    # Process command
    subparsers.add_parser('process', help='Process and store data in databases')
    
    # Embed command
    subparsers.add_parser('embed', help='Generate embeddings for semantic search')
    
    # Search command
    search_parser = subparsers.add_parser('search', help='Search for hotels')
    search_parser.add_argument('query', type=str, help='Search query')
    search_parser.add_argument('--method', choices=['semantic', 'hybrid'], default='hybrid',
                              help='Search method (default: hybrid)')
    search_parser.add_argument('--results', type=int, default=10,
                              help='Number of results to return (default: 10)')
    
    # Stats command
    subparsers.add_parser('stats', help='Show database statistics')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Initialize system
    system = MarriottAgenticAI()
    
    # Execute command
    try:
        if args.command == 'discover':
            system.discover_hotels(args.limit)
        
        elif args.command == 'scrape':
            system.scrape_hotel_details()
        
        elif args.command == 'attractions':
            system.collect_reviews_and_attractions()
        
        elif args.command == 'process':
            system.process_and_store_data()
        
        elif args.command == 'embed':
            system.generate_embeddings()
        
        elif args.command == 'search':
            system.search_hotels(args.query, args.method, args.results)
        
        elif args.command == 'stats':
            stats = system.sqlite.get_statistics()
            print("\n" + "="*50)
            print("DATABASE STATISTICS")
            print("="*50)
            print(f"Total Hotels:        {stats.get('total_hotels', 0)}")
            print(f"Total Attractions:   {stats.get('total_attractions', 0)}")
            print(f"Total Reviews:       {stats.get('total_reviews', 0)}")
            print(f"Total Images:        {stats.get('total_images', 0)}")
            print(f"Cities Covered:      {stats.get('cities_covered', 0)}")
            print(f"States Covered:      {stats.get('states_covered', 0)}")
            print(f"Embeddings Count:    {system.chroma.get_collection_count()}")
            print("="*50 + "\n")
        
    except KeyboardInterrupt:
        logger.info("\nOperation cancelled by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Command failed: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()