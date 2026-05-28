# """
# Embedding generator for Marriott Hotel AgenticAI System.
# Generates vector embeddings using sentence-transformers.
# """
# from sentence_transformers import SentenceTransformer
# from typing import List, Dict, Any, Optional
# from tqdm import tqdm
# from config.settings import EMBEDDING_MODEL, EMBEDDING_DIMENSION
# from utils.logger import setup_logger

# logger = setup_logger(__name__)


# class EmbeddingGenerator:
#     """Generates vector embeddings for hotel data using sentence-transformers."""
    
#     def __init__(self, model_name: str = EMBEDDING_MODEL):
#         """
#         Initialize embedding generator.
        
#         Args:
#             model_name: Name of the sentence-transformers model
#         """
#         logger.info(f"Loading embedding model: {model_name}")
#         try:
#             self.model = SentenceTransformer(model_name)
#             logger.info(f"Model loaded successfully. Embedding dimension: {EMBEDDING_DIMENSION}")
#         except Exception as e:
#             logger.error(f"Failed to load embedding model: {e}")
#             raise
    
#     def create_hotel_document(
#         self,
#         hotel_data: Dict[str, Any],
#         amenities: List[str],
#         nearby_attractions: List[Dict[str, Any]]
#     ) -> str:
#         """
#         Create combined text document for hotel embedding.
        
#         Args:
#             hotel_data: Hotel information dictionary
#             amenities: List of amenity names
#             nearby_attractions: List of nearby attraction dictionaries
            
#         Returns:
#             Combined text document
#         """
#         try:
#             # Extract key information
#             name = hotel_data.get('name', '')
#             description = hotel_data.get('description', '')
#             city = hotel_data.get('city', '')
#             state = hotel_data.get('state', '')
#             category = hotel_data.get('category', '')
#             brand = hotel_data.get('brand', '')
            
#             # Format amenities
#             amenities_text = ', '.join(amenities) if amenities else ''
            
#             # Format nearby attractions with distances
#             attractions_text = []
#             attraction_categories = set()
            
#             for attr in nearby_attractions[:10]:  # Limit to top 10 attractions
#                 attr_name = attr.get('name', '')
#                 distance = attr.get('distance_km', 0)
#                 category = attr.get('category', '')
                
#                 if attr_name:
#                     attractions_text.append(f"{attr_name} ({distance:.1f} km)")
#                 if category:
#                     attraction_categories.add(category)
            
#             attractions_str = ', '.join(attractions_text)
#             categories_str = ', '.join(attraction_categories)
            
#             # Combine all text
#             document_parts = [
#                 f"Hotel: {name}",
#                 f"Brand: {brand}" if brand else "",
#                 f"Location: {city}, {state}",
#                 f"Category: {category}" if category else "",
#                 f"Description: {description}" if description else "",
#                 f"Amenities: {amenities_text}" if amenities_text else "",
#                 f"Nearby Attractions: {attractions_str}" if attractions_str else "",
#                 f"Attraction Types: {categories_str}" if categories_str else ""
#             ]
            
#             # Filter out empty parts and join
#             document = ' | '.join(filter(None, document_parts))
            
#             return document
            
#         except Exception as e:
#             logger.error(f"Failed to create hotel document: {e}")
#             return ""
    
#     def generate_embedding(self, text: str) -> Optional[List[float]]:
#         """
#         Generate embedding for a single text.
        
#         Args:
#             text: Input text
            
#         Returns:
#             Embedding vector or None if failed
#         """
#         try:
#             if not text or not text.strip():
#                 logger.warning("Empty text provided for embedding")
#                 return None
            
#             embedding = self.model.encode(text, convert_to_numpy=True)
#             return embedding.tolist()
            
#         except Exception as e:
#             logger.error(f"Failed to generate embedding: {e}")
#             return None
    
#     def generate_batch_embeddings(
#         self,
#         texts: List[str],
#         batch_size: int = 32,
#         show_progress: bool = True
#     ) -> List[List[float]]:
#         """
#         Generate embeddings for multiple texts in batches.
        
#         Args:
#             texts: List of input texts
#             batch_size: Batch size for encoding
#             show_progress: Whether to show progress bar
            
#         Returns:
#             List of embedding vectors
#         """
#         try:
#             if not texts:
#                 logger.warning("Empty text list provided")
#                 return []
            
#             logger.info(f"Generating embeddings for {len(texts)} texts...")
            
#             # Filter out empty texts
#             valid_texts = [text for text in texts if text and text.strip()]
            
#             if len(valid_texts) != len(texts):
#                 logger.warning(f"Filtered out {len(texts) - len(valid_texts)} empty texts")
            
#             # Generate embeddings with progress bar
#             if show_progress:
#                 embeddings = self.model.encode(
#                     valid_texts,
#                     batch_size=batch_size,
#                     show_progress_bar=True,
#                     convert_to_numpy=True
#                 )
#             else:
#                 embeddings = self.model.encode(
#                     valid_texts,
#                     batch_size=batch_size,
#                     show_progress_bar=False,
#                     convert_to_numpy=True
#                 )
            
#             logger.info(f"Generated {len(embeddings)} embeddings")
#             return [emb.tolist() for emb in embeddings]
            
#         except Exception as e:
#             logger.error(f"Failed to generate batch embeddings: {e}")
#             return []
    
#     def create_hotel_metadata(
#         self,
#         hotel_data: Dict[str, Any],
#         amenities: List[str],
#         nearby_attractions: List[Dict[str, Any]]
#     ) -> Dict[str, Any]:
#         """
#         Create metadata dictionary for ChromaDB storage.
        
#         Args:
#             hotel_data: Hotel information dictionary
#             amenities: List of amenity names
#             nearby_attractions: List of nearby attraction dictionaries
            
#         Returns:
#             Metadata dictionary
#         """
#         try:
#             # Extract attraction information
#             attraction_names = []
#             attraction_categories = set()
            
#             for attr in nearby_attractions[:10]:
#                 name = attr.get('name')
#                 distance = attr.get('distance_km', 0)
#                 category = attr.get('category')
                
#                 if name:
#                     attraction_names.append(f"{name} ({distance:.1f} km)")
#                 if category:
#                     attraction_categories.add(category)
            
#             # Create metadata
#             metadata = {
#                 'name': hotel_data.get('name', ''),
#                 'city': hotel_data.get('city', ''),
#                 'state': hotel_data.get('state', ''),
#                 'brand': hotel_data.get('brand', ''),
#                 'category': hotel_data.get('category', ''),
#                 'star_rating': hotel_data.get('star_rating'),
#                 'amenities_text': ', '.join(amenities[:20]),  # Limit to 20 amenities
#                 'nearby_attractions': attraction_names,
#                 'attraction_categories': list(attraction_categories)
#             }
            
#             # Remove None values
#             metadata = {k: v for k, v in metadata.items() if v is not None}
            
#             return metadata
            
#         except Exception as e:
#             logger.error(f"Failed to create hotel metadata: {e}")
#             return {}
    
#     def process_hotels_for_embeddings(
#         self,
#         hotels_data: List[Dict[str, Any]],
#         amenities_map: Dict[str, List[str]],
#         attractions_map: Dict[str, List[Dict[str, Any]]]
#     ) -> tuple[List[str], List[List[float]], List[Dict[str, Any]], List[str]]:
#         """
#         Process multiple hotels to generate embeddings and metadata.
        
#         Args:
#             hotels_data: List of hotel dictionaries
#             amenities_map: Map of hotel_id to amenities list
#             attractions_map: Map of hotel_id to attractions list
            
#         Returns:
#             Tuple of (hotel_ids, embeddings, metadatas, documents)
#         """
#         try:
#             hotel_ids = []
#             documents = []
#             metadatas = []
            
#             logger.info(f"Processing {len(hotels_data)} hotels for embeddings...")
            
#             # Create documents and metadata
#             for hotel in tqdm(hotels_data, desc="Creating documents"):
#                 hotel_id = hotel.get('hotel_id')
#                 if not hotel_id:
#                     continue
                
#                 amenities = amenities_map.get(hotel_id, [])
#                 attractions = attractions_map.get(hotel_id, [])
                
#                 # Create document
#                 document = self.create_hotel_document(hotel, amenities, attractions)
#                 if not document:
#                     continue
                
#                 # Create metadata
#                 metadata = self.create_hotel_metadata(hotel, amenities, attractions)
                
#                 hotel_ids.append(hotel_id)
#                 documents.append(document)
#                 metadatas.append(metadata)
            
#             # Generate embeddings in batch
#             logger.info("Generating embeddings...")
#             embeddings = self.generate_batch_embeddings(documents, show_progress=True)
            
#             if len(embeddings) != len(hotel_ids):
#                 logger.error("Embedding count mismatch")
#                 return [], [], [], []
            
#             logger.info(f"Successfully processed {len(hotel_ids)} hotels")
#             return hotel_ids, embeddings, metadatas, documents
            
#         except Exception as e:
#             logger.error(f"Failed to process hotels for embeddings: {e}")
#             return [], [], [], []
    
#     def generate_query_embedding(self, query: str) -> Optional[List[float]]:
#         """
#         Generate embedding for a search query.
        
#         Args:
#             query: Search query text
            
#         Returns:
#             Query embedding vector or None
#         """
#         try:
#             if not query or not query.strip():
#                 logger.warning("Empty query provided")
#                 return None
            
#             logger.debug(f"Generating embedding for query: {query}")
#             embedding = self.model.encode(query, convert_to_numpy=True)
#             return embedding.tolist()
            
#         except Exception as e:
#             logger.error(f"Failed to generate query embedding: {e}")
#             return None

"""
Embedding generator for Marriott Hotel AgenticAI System.
Generates vector embeddings using sentence-transformers.
Enhanced for better RAG retrieval and Travel Agent AI capabilities.
"""

from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
from tqdm import tqdm
from config.settings import EMBEDDING_MODEL, EMBEDDING_DIMENSION
from utils.logger import setup_logger

logger = setup_logger(__name__)


class EmbeddingGenerator:
    """Generates vector embeddings for hotel data using sentence-transformers."""

    def __init__(self, model_name: str = EMBEDDING_MODEL):
        """
        Initialize embedding generator.

        Args:
            model_name: Name of the sentence-transformers model
        """
        logger.info(f"Loading embedding model: {model_name}")

        try:
            self.model = SentenceTransformer(model_name)
            logger.info(
                f"Model loaded successfully. Embedding dimension: {EMBEDDING_DIMENSION}"
            )
        except Exception as e:
            logger.error(f"Failed to load embedding model: {e}")
            raise

    def create_hotel_document(
        self,
        hotel_data: Dict[str, Any],
        amenities: List[str],
        nearby_attractions: List[Dict[str, Any]]
    ) -> str:
        """
        Create combined text document for hotel embedding.

        Args:
            hotel_data: Hotel information dictionary
            amenities: List of amenity names
            nearby_attractions: List of nearby attraction dictionaries

        Returns:
            Combined text document optimized for semantic search
        """

        try:
            # =========================
            # BASIC HOTEL INFORMATION
            # =========================

            name = hotel_data.get('name', '')
            description = hotel_data.get('description', '')
            city = hotel_data.get('city', '')
            state = hotel_data.get('state', '')
            category = hotel_data.get('category', '')
            brand = hotel_data.get('brand', '')
            address = hotel_data.get('address', '')
            star_rating = hotel_data.get('star_rating', '')
            rating = hotel_data.get('rating', '')
            total_reviews = hotel_data.get('user_ratings_total', '')
            price_level = hotel_data.get('price_level', '')
            website = hotel_data.get('website', '')
            phone = hotel_data.get('phone', '')
            business_status = hotel_data.get('business_status', '')
            hotel_types = hotel_data.get('types', [])

            # =========================
            # AMENITIES
            # =========================

            amenities_text = ', '.join(amenities) if amenities else ''

            # =========================
            # ATTRACTIONS
            # =========================

            attractions_text = []
            attraction_categories = set()

            for attr in nearby_attractions[:15]:

                attr_name = attr.get('name', '')
                distance = attr.get('distance_km', 0)
                attr_category = attr.get('category', '')
                attr_rating = attr.get('rating', '')

                if attr_name:
                    attraction_entry = (
                        f"{attr_name} "
                        f"({distance:.1f} km, "
                        f"category: {attr_category}, "
                        f"rating: {attr_rating})"
                    )

                    attractions_text.append(attraction_entry)

                if attr_category:
                    attraction_categories.add(attr_category)

            attractions_str = ', '.join(attractions_text)
            attraction_categories_str = ', '.join(attraction_categories)

            # =========================
            # REVIEW SUMMARIES
            # =========================

            reviews = hotel_data.get('reviews', [])

            review_snippets = []

            for review in reviews[:5]:

                review_text = review.get('review_text', '')

                if review_text:
                    review_snippets.append(review_text[:250])

            reviews_text = ' | '.join(review_snippets)

            # =========================
            # SEARCH BOOST TAGS
            # =========================

            luxury_keywords = [
                'luxury',
                'premium',
                '5-star',
                'resort',
                'spa',
                'fine dining'
            ]

            business_keywords = [
                'business',
                'conference',
                'meeting room',
                'corporate',
                'workspace'
            ]

            family_keywords = [
                'family',
                'kids',
                'children',
                'pool',
                'suite'
            ]

            beach_keywords = [
                'beach',
                'sea',
                'ocean',
                'waterfront'
            ]

            hotel_context_tags = []

            full_text = (
                f"{description} "
                f"{amenities_text} "
                f"{reviews_text}"
            ).lower()

            for keyword in luxury_keywords:
                if keyword in full_text:
                    hotel_context_tags.append("luxury")

            for keyword in business_keywords:
                if keyword in full_text:
                    hotel_context_tags.append("business")

            for keyword in family_keywords:
                if keyword in full_text:
                    hotel_context_tags.append("family")

            for keyword in beach_keywords:
                if keyword in full_text:
                    hotel_context_tags.append("beach")

            context_tags = ', '.join(set(hotel_context_tags))

            # =========================
            # FINAL DOCUMENT
            # =========================

            document_parts = [

                # Core identity
                f"Hotel Name: {name}",
                f"Hotel Brand: {brand}" if brand else "",
                f"Hotel Category: {category}" if category else "",

                # Location
                f"Location: {city}, {state}, India",
                f"Address: {address}" if address else "",

                # Ratings
                f"Star Rating: {star_rating}" if star_rating else "",
                f"Guest Rating: {rating}" if rating else "",
                f"Total Reviews: {total_reviews}" if total_reviews else "",

                # Pricing
                f"Price Level: {price_level}" if price_level else "",

                # Description
                f"Hotel Description: {description}" if description else "",

                # Amenities
                f"Amenities: {amenities_text}" if amenities_text else "",

                # Attractions
                f"Nearby Attractions: {attractions_str}" if attractions_str else "",
                f"Nearby Attraction Categories: {attraction_categories_str}"
                if attraction_categories_str else "",

                # Reviews
                f"Guest Reviews: {reviews_text}" if reviews_text else "",

                # Search tags
                f"Travel Tags: {context_tags}" if context_tags else "",

                # Metadata
                f"Business Status: {business_status}" if business_status else "",
                f"Hotel Types: {', '.join(hotel_types)}" if hotel_types else "",

                # Contact
                f"Website: {website}" if website else "",
                f"Phone: {phone}" if phone else ""
            ]

            # Remove empty values
            document_parts = [part for part in document_parts if part]

            # Final document
            document = " | ".join(document_parts)

            return document

        except Exception as e:
            logger.error(f"Failed to create hotel document: {e}")
            return ""

    def generate_embedding(self, text: str) -> Optional[List[float]]:
        """
        Generate embedding for a single text.

        Args:
            text: Input text

        Returns:
            Embedding vector or None if failed
        """

        try:

            if not text or not text.strip():
                logger.warning("Empty text provided for embedding")
                return None

            embedding = self.model.encode(
                text,
                convert_to_numpy=True,
                normalize_embeddings=True
            )

            return embedding.tolist()

        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
            return None

    def generate_batch_embeddings(
        self,
        texts: List[str],
        batch_size: int = 32,
        show_progress: bool = True
    ) -> List[List[float]]:
        """
        Generate embeddings for multiple texts in batches.

        Args:
            texts: List of input texts
            batch_size: Batch size for encoding
            show_progress: Whether to show progress bar

        Returns:
            List of embedding vectors
        """

        try:

            if not texts:
                logger.warning("Empty text list provided")
                return []

            logger.info(f"Generating embeddings for {len(texts)} texts...")

            valid_texts = [
                text for text in texts
                if text and text.strip()
            ]

            if len(valid_texts) != len(texts):

                logger.warning(
                    f"Filtered out "
                    f"{len(texts) - len(valid_texts)} empty texts"
                )

            embeddings = self.model.encode(
                valid_texts,
                batch_size=batch_size,
                show_progress_bar=show_progress,
                convert_to_numpy=True,
                normalize_embeddings=True
            )

            logger.info(f"Generated {len(embeddings)} embeddings")

            return [emb.tolist() for emb in embeddings]

        except Exception as e:
            logger.error(f"Failed to generate batch embeddings: {e}")
            return []

    def create_hotel_metadata(
        self,
        hotel_data: Dict[str, Any],
        amenities: List[str],
        nearby_attractions: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Create metadata dictionary for ChromaDB storage.

        Args:
            hotel_data: Hotel information dictionary
            amenities: List of amenity names
            nearby_attractions: List of nearby attraction dictionaries

        Returns:
            Metadata dictionary optimized for filtering
        """

        try:

            attraction_names = []
            attraction_categories = set()

            for attr in nearby_attractions[:15]:

                name = attr.get('name')
                distance = attr.get('distance_km', 0)
                category = attr.get('category')

                if name:
                    attraction_names.append(
                        f"{name} ({distance:.1f} km)"
                    )

                if category:
                    attraction_categories.add(category)

            metadata = {

                # Basic info
                'name': hotel_data.get('name', ''),
                'city': hotel_data.get('city', ''),
                'state': hotel_data.get('state', ''),
                'country': 'India',

                # Hotel classification
                'brand': hotel_data.get('brand', ''),
                'category': hotel_data.get('category', ''),
                'star_rating': hotel_data.get('star_rating'),
                'price_level': hotel_data.get('price_level'),

                # Ratings
                'rating': hotel_data.get('rating'),
                'user_ratings_total': hotel_data.get('user_ratings_total'),

                # Amenities
                'amenities_text': ', '.join(amenities[:30]),

                # Attractions
                'nearby_attractions': attraction_names,
                'attraction_categories': list(attraction_categories),

                # AI optimization
                'business_status': hotel_data.get('business_status'),
                'hotel_types': ', '.join(hotel_data.get('types', [])),

                # Contact
                'website': hotel_data.get('website', ''),
                'phone': hotel_data.get('phone', ''),

                # Coordinates
                'latitude': hotel_data.get('latitude'),
                'longitude': hotel_data.get('longitude')
            }

            # Remove None values
            metadata = {
                k: v for k, v in metadata.items()
                if v is not None
            }

            return metadata

        except Exception as e:
            logger.error(f"Failed to create hotel metadata: {e}")
            return {}

    def process_hotels_for_embeddings(
        self,
        hotels_data: List[Dict[str, Any]],
        amenities_map: Dict[str, List[str]],
        attractions_map: Dict[str, List[Dict[str, Any]]]
    ) -> tuple[List[str], List[List[float]], List[Dict[str, Any]], List[str]]:
        """
        Process multiple hotels to generate embeddings and metadata.

        Args:
            hotels_data: List of hotel dictionaries
            amenities_map: Map of hotel_id to amenities list
            attractions_map: Map of hotel_id to attractions list

        Returns:
            Tuple of:
            (
                hotel_ids,
                embeddings,
                metadatas,
                documents
            )
        """

        try:

            hotel_ids = []
            documents = []
            metadatas = []

            logger.info(
                f"Processing {len(hotels_data)} hotels for embeddings..."
            )

            for hotel in tqdm(
                hotels_data,
                desc="Creating documents"
            ):

                hotel_id = hotel.get('hotel_id')

                if not hotel_id:
                    continue

                amenities = amenities_map.get(hotel_id, [])
                attractions = attractions_map.get(hotel_id, [])

                document = self.create_hotel_document(
                    hotel,
                    amenities,
                    attractions
                )

                if not document:
                    continue

                metadata = self.create_hotel_metadata(
                    hotel,
                    amenities,
                    attractions
                )

                hotel_ids.append(hotel_id)
                documents.append(document)
                metadatas.append(metadata)

            logger.info("Generating embeddings...")

            embeddings = self.generate_batch_embeddings(
                documents,
                show_progress=True
            )

            if len(embeddings) != len(hotel_ids):

                logger.error("Embedding count mismatch")

                return [], [], [], []

            logger.info(
                f"Successfully processed {len(hotel_ids)} hotels"
            )

            return (
                hotel_ids,
                embeddings,
                metadatas,
                documents
            )

        except Exception as e:
            logger.error(
                f"Failed to process hotels for embeddings: {e}"
            )

            return [], [], [], []

    def generate_query_embedding(
        self,
        query: str
    ) -> Optional[List[float]]:
        """
        Generate embedding for a search query.

        Args:
            query: Search query text

        Returns:
            Query embedding vector or None
        """

        try:

            if not query or not query.strip():
                logger.warning("Empty query provided")
                return None

            logger.debug(
                f"Generating embedding for query: {query}"
            )

            embedding = self.model.encode(
                query,
                convert_to_numpy=True,
                normalize_embeddings=True
            )

            return embedding.tolist()

        except Exception as e:
            logger.error(
                f"Failed to generate query embedding: {e}"
            )

            return None