"""
Batch processor for orchestrating data normalization and embedding generation.
Handles large datasets efficiently with progress tracking.
"""
from typing import Dict, Any, List, Tuple
from tqdm import tqdm
from database.sqlite_manager import SQLiteManager
from database.chroma_manager import ChromaManager
from processors.data_normalizer import DataNormalizer
from processors.embedding_generator import EmbeddingGenerator
from utils.logger import setup_logger

logger = setup_logger(__name__)


class BatchProcessor:
    """Orchestrates batch processing of hotel data."""
    
    def __init__(
        self,
        sqlite_manager: SQLiteManager,
        chroma_manager: ChromaManager,
        normalizer: DataNormalizer,
        embedding_generator: EmbeddingGenerator
    ):
        """
        Initialize batch processor.
        
        Args:
            sqlite_manager: SQLite database manager
            chroma_manager: ChromaDB manager
            normalizer: Data normalizer
            embedding_generator: Embedding generator
        """
        self.sqlite = sqlite_manager
        self.chroma = chroma_manager
        self.normalizer = normalizer
        self.embedder = embedding_generator
        logger.info("Batch processor initialized")
    
    def process_and_store_hotels(
        self,
        raw_hotels: List[Dict[str, Any]],
        detailed_info_map: Dict[str, Dict[str, Any]] = None
    ) -> Tuple[int, int]:
        """
        Process and store hotel data in databases.
        
        Args:
            raw_hotels: List of raw hotel dictionaries
            detailed_info_map: Map of place_id to detailed info
            
        Returns:
            Tuple of (successful_count, failed_count)
        """
        successful = 0
        failed = 0
        
        detailed_info_map = detailed_info_map or {}
        
        logger.info(f"Processing {len(raw_hotels)} hotels...")
        
        for raw_hotel in tqdm(raw_hotels, desc="Processing hotels"):
            try:
                place_id = raw_hotel.get('place_id')
                detailed_info = detailed_info_map.get(place_id)
                
                # Normalize hotel data
                normalized = self.normalizer.normalize_hotel_data(raw_hotel, detailed_info)
                if not normalized:
                    failed += 1
                    continue
                
                # Insert into SQLite
                if self.sqlite.insert_hotel(normalized):
                    successful += 1
                else:
                    failed += 1
                    
            except Exception as e:
                logger.error(f"Failed to process hotel: {e}")
                failed += 1
        
        logger.info(f"Hotels processed: {successful} successful, {failed} failed")
        return successful, failed
    
    def process_and_store_amenities(
        self,
        amenities_map: Dict[str, List[str]]
    ) -> Tuple[int, int]:
        """
        Process and store amenities data.
        
        Args:
            amenities_map: Map of hotel_id to amenities list
            
        Returns:
            Tuple of (successful_count, failed_count)
        """
        successful = 0
        failed = 0
        
        logger.info(f"Processing amenities for {len(amenities_map)} hotels...")
        
        for hotel_id, amenities_list in tqdm(amenities_map.items(), desc="Processing amenities"):
            try:
                amenities, links = self.normalizer.normalize_amenities(amenities_list, hotel_id)
                
                # Insert amenities
                for amenity in amenities:
                    self.sqlite.insert_amenity(
                        amenity['amenity_id'],
                        amenity['name'],
                        amenity.get('category'),
                        amenity.get('icon_url')
                    )
                
                # Insert links
                for link in links:
                    if self.sqlite.link_hotel_amenity(
                        link['hotel_id'],
                        link['amenity_id'],
                        link['is_available']
                    ):
                        successful += 1
                    else:
                        failed += 1
                        
            except Exception as e:
                logger.error(f"Failed to process amenities for hotel {hotel_id}: {e}")
                failed += 1
        
        logger.info(f"Amenities processed: {successful} successful, {failed} failed")
        return successful, failed
    
    def process_and_store_reviews(
        self,
        reviews_map: Dict[str, List[Dict[str, Any]]]
    ) -> Tuple[int, int]:
        """
        Process and store reviews data.
        
        Args:
            reviews_map: Map of hotel_id to reviews list
            
        Returns:
            Tuple of (successful_count, failed_count)
        """
        successful = 0
        failed = 0
        
        logger.info(f"Processing reviews for {len(reviews_map)} hotels...")
        
        for hotel_id, reviews_list in tqdm(reviews_map.items(), desc="Processing reviews"):
            try:
                normalized_reviews = self.normalizer.normalize_reviews(reviews_list, hotel_id)
                
                for review in normalized_reviews:
                    if self.sqlite.insert_review(review):
                        successful += 1
                    else:
                        failed += 1
                        
            except Exception as e:
                logger.error(f"Failed to process reviews for hotel {hotel_id}: {e}")
                failed += 1
        
        logger.info(f"Reviews processed: {successful} successful, {failed} failed")
        return successful, failed
    
    def process_and_store_attractions(
        self,
        attractions_data: List[Dict[str, Any]],
        hotel_attraction_mappings: List[Dict[str, Any]]
    ) -> Tuple[int, int]:
        """
        Process and store attractions data.
        
        Args:
            attractions_data: List of attraction dictionaries
            hotel_attraction_mappings: List of hotel-attraction mapping dictionaries
            
        Returns:
            Tuple of (successful_count, failed_count)
        """
        successful = 0
        failed = 0
        
        logger.info(f"Processing {len(attractions_data)} attractions...")
        
        # Process attractions
        for raw_attraction in tqdm(attractions_data, desc="Processing attractions"):
            try:
                normalized = self.normalizer.normalize_attraction_data(raw_attraction)
                if not normalized:
                    failed += 1
                    continue
                
                if self.sqlite.insert_attraction(normalized):
                    successful += 1
                else:
                    failed += 1
                    
            except Exception as e:
                logger.error(f"Failed to process attraction: {e}")
                failed += 1
        
        # Process mappings
        mapping_success = 0
        mapping_failed = 0
        
        logger.info(f"Processing {len(hotel_attraction_mappings)} hotel-attraction mappings...")
        
        for mapping in tqdm(hotel_attraction_mappings, desc="Processing mappings"):
            try:
                if self.sqlite.link_hotel_attraction(
                    mapping['hotel_id'],
                    mapping['attraction_id'],
                    mapping['distance_km']
                ):
                    mapping_success += 1
                else:
                    mapping_failed += 1
                    
            except Exception as e:
                logger.error(f"Failed to process mapping: {e}")
                mapping_failed += 1
        
        logger.info(f"Attractions: {successful} successful, {failed} failed")
        logger.info(f"Mappings: {mapping_success} successful, {mapping_failed} failed")
        
        return successful, failed
    
    def generate_and_store_embeddings(
        self,
        hotels_data: List[Dict[str, Any]],
        batch_size: int = 32
    ) -> Tuple[int, int]:
        """
        Generate embeddings and store in ChromaDB.
        
        Args:
            hotels_data: List of hotel dictionaries
            batch_size: Batch size for embedding generation
            
        Returns:
            Tuple of (successful_count, failed_count)
        """
        try:
            logger.info(f"Generating embeddings for {len(hotels_data)} hotels...")
            
            # Build amenities and attractions maps
            amenities_map = {}
            attractions_map = {}
            
            for hotel in hotels_data:
                hotel_id = hotel.get('hotel_id')
                if not hotel_id:
                    continue
                
                amenities_map[hotel_id] = self.sqlite.get_hotel_amenities(hotel_id)
                attractions_map[hotel_id] = self.sqlite.get_hotel_attractions(hotel_id)
            
            # Process hotels for embeddings
            hotel_ids, embeddings, metadatas, documents = self.embedder.process_hotels_for_embeddings(
                hotels_data,
                amenities_map,
                attractions_map
            )
            
            if not hotel_ids:
                logger.error("No embeddings generated")
                return 0, len(hotels_data)
            
            # Store in ChromaDB in batches
            successful = 0
            failed = 0
            
            for i in range(0, len(hotel_ids), batch_size):
                batch_ids = hotel_ids[i:i+batch_size]
                batch_embeddings = embeddings[i:i+batch_size]
                batch_metadatas = metadatas[i:i+batch_size]
                batch_documents = documents[i:i+batch_size]
                
                if self.chroma.add_batch_embeddings(
                    batch_ids,
                    batch_embeddings,
                    batch_metadatas,
                    batch_documents
                ):
                    successful += len(batch_ids)
                else:
                    failed += len(batch_ids)
            
            logger.info(f"Embeddings stored: {successful} successful, {failed} failed")
            return successful, failed
            
        except Exception as e:
            logger.error(f"Failed to generate and store embeddings: {e}")
            return 0, len(hotels_data)