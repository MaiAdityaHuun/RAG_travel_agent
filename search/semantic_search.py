# """
# Semantic search implementation using ChromaDB vector similarity.
# Enables natural language queries for hotel discovery.
# """
# from typing import List, Dict, Any, Optional
# from database.chroma_manager import ChromaManager
# from database.sqlite_manager import SQLiteManager
# from processors.embedding_generator import EmbeddingGenerator
# from utils.logger import setup_logger
# from config.settings import DEFAULT_SEARCH_RESULTS

# logger = setup_logger(__name__)


# class SemanticSearch:
#     """Performs semantic search on hotel embeddings."""
    
#     def __init__(
#         self,
#         chroma_manager: ChromaManager,
#         sqlite_manager: SQLiteManager,
#         embedding_generator: EmbeddingGenerator
#     ):
#         """
#         Initialize semantic search.
        
#         Args:
#             chroma_manager: ChromaDB manager instance
#             sqlite_manager: SQLite manager instance
#             embedding_generator: Embedding generator instance
#         """
#         self.chroma = chroma_manager
#         self.sqlite = sqlite_manager
#         self.embedder = embedding_generator
#         logger.info("Semantic search initialized")
    
#     def search(
#         self,
#         query: str,
#         n_results: int = DEFAULT_SEARCH_RESULTS,
#         filters: Optional[Dict[str, Any]] = None
#     ) -> List[Dict[str, Any]]:
#         """
#         Perform semantic search for hotels.
        
#         Args:
#             query: Natural language search query
#             n_results: Number of results to return
#             filters: Optional metadata filters (city, state, category, etc.)
            
#         Returns:
#             List of hotel results with similarity scores
#         """
#         try:
#             logger.info(f"Semantic search query: '{query}'")
            
#             # Generate query embedding
#             query_embedding = self.embedder.generate_query_embedding(query)
#             if not query_embedding:
#                 logger.error("Failed to generate query embedding")
#                 return []
            
#             # Search ChromaDB
#             results = self.chroma.search_similar(
#                 query_embedding=query_embedding,
#                 n_results=n_results,
#                 filters=filters
#             )
            
#             if not results['ids']:
#                 logger.info("No results found")
#                 return []
            
#             # Enrich results with full hotel data from SQLite
#             enriched_results = []
#             for i, hotel_id in enumerate(results['ids']):
#                 hotel_data = self.sqlite.get_hotel(hotel_id)
#                 if hotel_data:
#                     # Add similarity score (convert distance to similarity)
#                     similarity_score = 1 - results['distances'][i]
                    
#                     enriched_results.append({
#                         'hotel': hotel_data,
#                         'similarity_score': round(similarity_score, 4),
#                         'metadata': results['metadatas'][i],
#                         'amenities': self.sqlite.get_hotel_amenities(hotel_id),
#                         'nearby_attractions': self.sqlite.get_hotel_attractions(hotel_id)[:5]
#                     })
            
#             logger.info(f"Found {len(enriched_results)} semantic search results")
#             return enriched_results
            
#         except Exception as e:
#             logger.error(f"Semantic search failed: {e}")
#             return []
    
#     def search_by_attraction_type(
#         self,
#         attraction_type: str,
#         n_results: int = DEFAULT_SEARCH_RESULTS
#     ) -> List[Dict[str, Any]]:
#         """
#         Search hotels near specific attraction types.
        
#         Args:
#             attraction_type: Type of attraction (beach, museum, park, etc.)
#             n_results: Number of results to return
            
#         Returns:
#             List of hotel results
#         """
#         try:
#             # Create query focused on attraction type
#             query = f"hotels near {attraction_type}"
            
#             # Use metadata filter for attraction categories
#             filters = {
#                 'attraction_categories': {'$contains': attraction_type}
#             }
            
#             return self.search(query, n_results, filters)
            
#         except Exception as e:
#             logger.error(f"Attraction-based search failed: {e}")
#             return []
    
#     def search_with_amenities(
#         self,
#         query: str,
#         required_amenities: List[str],
#         n_results: int = DEFAULT_SEARCH_RESULTS
#     ) -> List[Dict[str, Any]]:
#         """
#         Search hotels with specific amenities.
        
#         Args:
#             query: Natural language search query
#             required_amenities: List of required amenity names
#             n_results: Number of results to return
            
#         Returns:
#             List of hotel results filtered by amenities
#         """
#         try:
#             # Perform semantic search
#             results = self.search(query, n_results * 2)  # Get more results for filtering
            
#             # Filter by required amenities
#             filtered_results = []
#             for result in results:
#                 hotel_amenities = set(result['amenities'])
#                 if all(amenity.lower() in ' '.join(hotel_amenities).lower() for amenity in required_amenities):
#                     filtered_results.append(result)
#                     if len(filtered_results) >= n_results:
#                         break
            
#             logger.info(f"Found {len(filtered_results)} hotels with required amenities")
#             return filtered_results
            
#         except Exception as e:
#             logger.error(f"Amenity-filtered search failed: {e}")
#             return []

"""
Advanced semantic search implementation using ChromaDB vector similarity.
Optimized for RAG pipelines, Travel Agent AI, conversational retrieval,
intent-aware ranking, hybrid semantic filtering, and recommendation systems.
"""

from typing import List, Dict, Any, Optional
from collections import Counter
import math

from database.chroma_manager import ChromaManager
from database.sqlite_manager import SQLiteManager
from processors.embedding_generator import EmbeddingGenerator
from utils.logger import setup_logger
from config.settings import DEFAULT_SEARCH_RESULTS

logger = setup_logger(__name__)


class SemanticSearch:
    """
    Performs advanced semantic search on hotel embeddings.
    Enhanced for:
    - RAG retrieval quality
    - Travel itinerary generation
    - Conversational hotel discovery
    - Personalized recommendations
    - Amenity + attraction ranking
    """

    def __init__(
        self,
        chroma_manager: ChromaManager,
        sqlite_manager: SQLiteManager,
        embedding_generator: EmbeddingGenerator
    ):
        """
        Initialize semantic search.

        Args:
            chroma_manager: ChromaDB manager instance
            sqlite_manager: SQLite manager instance
            embedding_generator: Embedding generator instance
        """

        self.chroma = chroma_manager
        self.sqlite = sqlite_manager
        self.embedder = embedding_generator

        logger.info("Advanced semantic search initialized")

    # ==========================================================
    # MAIN SEARCH
    # ==========================================================

    def search(
        self,
        query: str,
        n_results: int = DEFAULT_SEARCH_RESULTS,
        filters: Optional[Dict[str, Any]] = None,
        min_similarity: float = 0.35,
        include_reasoning: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Perform semantic search for hotels.

        Args:
            query: Natural language search query
            n_results: Number of results
            filters: Metadata filters
            min_similarity: Minimum semantic similarity
            include_reasoning: Add AI ranking explanations

        Returns:
            Ranked hotel results
        """

        try:
            logger.info(f"Semantic search query: '{query}'")

            # -----------------------------------------
            # Query preprocessing
            # -----------------------------------------
            processed_query = self._enhance_query(query)

            # -----------------------------------------
            # Generate embedding
            # -----------------------------------------
            query_embedding = self.embedder.generate_query_embedding(
                processed_query
            )

            if not query_embedding:
                logger.error("Failed to generate query embedding")
                return []

            # -----------------------------------------
            # Search vector database
            # -----------------------------------------
            results = self.chroma.search_similar(
                query_embedding=query_embedding,
                n_results=max(n_results * 3, 20),
                filters=filters
            )

            if not results or not results.get('ids'):
                logger.info("No semantic search results found")
                return []

            enriched_results = []

            # -----------------------------------------
            # Intent extraction
            # -----------------------------------------
            query_intents = self._extract_query_intents(query)

            for i, hotel_id in enumerate(results['ids']):

                try:
                    hotel_data = self.sqlite.get_hotel(hotel_id)

                    if not hotel_data:
                        continue

                    metadata = results['metadatas'][i]
                    distance = results['distances'][i]

                    semantic_similarity = max(
                        0.0,
                        1 - float(distance)
                    )

                    if semantic_similarity < min_similarity:
                        continue

                    # -----------------------------------------
                    # Fetch enrichment data
                    # -----------------------------------------
                    amenities = self.sqlite.get_hotel_amenities(
                        hotel_id
                    )

                    attractions = self.sqlite.get_hotel_attractions(
                        hotel_id
                    )

                    # -----------------------------------------
                    # AI ranking
                    # -----------------------------------------
                    ranking_score = self._calculate_final_ranking(
                        query=query,
                        semantic_similarity=semantic_similarity,
                        hotel_data=hotel_data,
                        amenities=amenities,
                        attractions=attractions,
                        metadata=metadata,
                        query_intents=query_intents
                    )

                    # -----------------------------------------
                    # AI explanation
                    # -----------------------------------------
                    reasoning = None

                    if include_reasoning:
                        reasoning = self._generate_result_reasoning(
                            query=query,
                            hotel_data=hotel_data,
                            amenities=amenities,
                            attractions=attractions,
                            similarity_score=semantic_similarity
                        )

                    # -----------------------------------------
                    # Travel AI insights
                    # -----------------------------------------
                    travel_summary = self._generate_travel_summary(
                        hotel_data,
                        amenities,
                        attractions
                    )

                    enriched_results.append({
                        'hotel': hotel_data,

                        'semantic_similarity': round(
                            semantic_similarity,
                            4
                        ),

                        'ranking_score': round(
                            ranking_score,
                            4
                        ),

                        'metadata': metadata,

                        'amenities': amenities,

                        'nearby_attractions': attractions[:10],

                        'travel_summary': travel_summary,

                        'reasoning': reasoning,

                        'query_intents': query_intents
                    })

                except Exception as inner_error:
                    logger.warning(
                        f"Failed processing hotel "
                        f"{hotel_id}: {inner_error}"
                    )
                    continue

            # -----------------------------------------
            # Sort by final ranking score
            # -----------------------------------------
            enriched_results.sort(
                key=lambda x: x['ranking_score'],
                reverse=True
            )

            final_results = enriched_results[:n_results]

            logger.info(
                f"Found {len(final_results)} semantic results"
            )

            return final_results

        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []

    # ==========================================================
    # ATTRACTION SEARCH
    # ==========================================================

    def search_by_attraction_type(
        self,
        attraction_type: str,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search hotels near specific attraction types.
        """

        try:
            query = f"hotels near {attraction_type}"

            filters = {
                'attraction_categories': {
                    '$contains': attraction_type
                }
            }

            return self.search(
                query=query,
                n_results=n_results,
                filters=filters
            )

        except Exception as e:
            logger.error(
                f"Attraction-based search failed: {e}"
            )
            return []

    # ==========================================================
    # AMENITY SEARCH
    # ==========================================================

    def search_with_amenities(
        self,
        query: str,
        required_amenities: List[str],
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search hotels with required amenities.
        """

        try:
            results = self.search(
                query=query,
                n_results=n_results * 3
            )

            filtered_results = []

            required_amenities_lower = [
                a.lower() for a in required_amenities
            ]

            for result in results:

                hotel_amenities = [
                    amenity.lower()
                    for amenity in result['amenities']
                ]

                matched = all(
                    any(req in hotel_am
                        for hotel_am in hotel_amenities)
                    for req in required_amenities_lower
                )

                if matched:
                    filtered_results.append(result)

                if len(filtered_results) >= n_results:
                    break

            logger.info(
                f"Found {len(filtered_results)} "
                f"hotels with required amenities"
            )

            return filtered_results

        except Exception as e:
            logger.error(
                f"Amenity-filtered search failed: {e}"
            )
            return []

    # ==========================================================
    # CITY SEARCH
    # ==========================================================

    def search_by_city(
        self,
        city: str,
        query: Optional[str] = None,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search hotels within a specific city.
        """

        try:
            search_query = query or f"best hotels in {city}"

            filters = {
                'city': city
            }

            return self.search(
                query=search_query,
                n_results=n_results,
                filters=filters
            )

        except Exception as e:
            logger.error(
                f"City-based search failed: {e}"
            )
            return []

    # ==========================================================
    # LUXURY SEARCH
    # ==========================================================

    def search_luxury_hotels(
        self,
        city: Optional[str] = None,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search luxury hotels.
        """

        try:
            query = "luxury premium 5-star hotels with spa and fine dining"

            filters = {
                'category': 'Luxury'
            }

            if city:
                filters['city'] = city

            return self.search(
                query=query,
                n_results=n_results,
                filters=filters
            )

        except Exception as e:
            logger.error(
                f"Luxury hotel search failed: {e}"
            )
            return []

    # ==========================================================
    # FAMILY HOTELS
    # ==========================================================

    def search_family_hotels(
        self,
        city: Optional[str] = None,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search family-friendly hotels.
        """

        try:
            query = (
                "family friendly hotels with pool "
                "kids activities breakfast large rooms"
            )

            filters = {}

            if city:
                filters['city'] = city

            return self.search(
                query=query,
                n_results=n_results,
                filters=filters
            )

        except Exception as e:
            logger.error(
                f"Family hotel search failed: {e}"
            )
            return []

    # ==========================================================
    # BUSINESS HOTELS
    # ==========================================================

    def search_business_hotels(
        self,
        city: Optional[str] = None,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search business hotels.
        """

        try:
            query = (
                "business hotels with conference rooms "
                "wifi airport access executive lounge"
            )

            filters = {}

            if city:
                filters['city'] = city

            return self.search(
                query=query,
                n_results=n_results,
                filters=filters
            )

        except Exception as e:
            logger.error(
                f"Business hotel search failed: {e}"
            )
            return []

    # ==========================================================
    # QUERY ENHANCEMENT
    # ==========================================================

    def _enhance_query(
        self,
        query: str
    ) -> str:
        """
        Expand and enrich queries for better semantic retrieval.
        """

        query_lower = query.lower()

        expansions = []

        keyword_mapping = {
            'luxury': [
                'premium',
                '5-star',
                'high-end',
                'exclusive'
            ],

            'spa': [
                'wellness',
                'massage',
                'relaxation'
            ],

            'business': [
                'corporate',
                'executive',
                'conference'
            ],

            'family': [
                'kids',
                'children',
                'family-friendly'
            ],

            'beach': [
                'sea view',
                'coastal',
                'oceanfront'
            ]
        }

        for keyword, related_words in keyword_mapping.items():

            if keyword in query_lower:
                expansions.extend(related_words)

        enhanced_query = (
            query + " " + " ".join(expansions)
        )

        return enhanced_query.strip()

    # ==========================================================
    # QUERY INTENT EXTRACTION
    # ==========================================================

    def _extract_query_intents(
        self,
        query: str
    ) -> Dict[str, Any]:
        """
        Extract travel intent from query.
        """

        query_lower = query.lower()

        intents = {
            'luxury': False,
            'business': False,
            'family': False,
            'budget': False,
            'wellness': False,
            'romantic': False,
            'food': False,
            'beach': False,
            'shopping': False
        }

        mapping = {
            'luxury': ['luxury', 'premium', '5-star'],
            'business': ['business', 'corporate'],
            'family': ['family', 'kids', 'children'],
            'budget': ['cheap', 'budget', 'affordable'],
            'wellness': ['spa', 'wellness', 'massage'],
            'romantic': ['honeymoon', 'romantic'],
            'food': ['restaurant', 'food', 'dining'],
            'beach': ['beach', 'sea'],
            'shopping': ['mall', 'shopping']
        }

        for intent, keywords in mapping.items():

            if any(k in query_lower for k in keywords):
                intents[intent] = True

        return intents

    # ==========================================================
    # RANKING
    # ==========================================================

    def _calculate_final_ranking(
        self,
        query: str,
        semantic_similarity: float,
        hotel_data: Dict,
        amenities: List[str],
        attractions: List[Dict],
        metadata: Dict,
        query_intents: Dict
    ) -> float:
        """
        AI ranking score calculation.
        """

        score = semantic_similarity * 0.65

        # -----------------------------------------
        # Hotel rating
        # -----------------------------------------
        hotel_rating = hotel_data.get(
            'google_rating',
            hotel_data.get('star_rating', 0)
        ) or 0

        score += (
            min(float(hotel_rating) / 5, 1.0)
            * 0.15
        )

        # -----------------------------------------
        # Popularity
        # -----------------------------------------
        review_count = hotel_data.get(
            'user_ratings_total',
            0
        )

        popularity_score = min(
            math.log(review_count + 1, 10) / 5,
            1.0
        )

        score += popularity_score * 0.05

        # -----------------------------------------
        # Amenities bonus
        # -----------------------------------------
        amenity_bonus = self._calculate_amenity_bonus(
            amenities,
            query_intents
        )

        score += amenity_bonus * 0.10

        # -----------------------------------------
        # Attraction bonus
        # -----------------------------------------
        attraction_bonus = self._calculate_attraction_bonus(
            attractions,
            query_intents
        )

        score += attraction_bonus * 0.05

        return round(score, 4)

    def _calculate_amenity_bonus(
        self,
        amenities: List[str],
        query_intents: Dict
    ) -> float:
        """
        Amenity relevance bonus.
        """

        amenities_lower = [
            a.lower() for a in amenities
        ]

        bonus = 0.0

        if query_intents.get('wellness'):

            if any(
                'spa' in a or 'fitness' in a
                for a in amenities_lower
            ):
                bonus += 1

        if query_intents.get('business'):

            if any(
                'conference' in a or 'wifi' in a
                for a in amenities_lower
            ):
                bonus += 1

        if query_intents.get('family'):

            if any(
                'pool' in a or 'family' in a
                for a in amenities_lower
            ):
                bonus += 1

        return min(bonus / 3, 1.0)

    def _calculate_attraction_bonus(
        self,
        attractions: List[Dict],
        query_intents: Dict
    ) -> float:
        """
        Attraction relevance bonus.
        """

        if not attractions:
            return 0.0

        categories = []

        for attr in attractions:
            cat = attr.get('category')

            if cat:
                categories.append(cat.lower())

        counter = Counter(categories)

        bonus = 0.0

        if query_intents.get('shopping'):
            bonus += counter.get('shopping_mall', 0)

        if query_intents.get('beach'):
            bonus += counter.get('tourist_attraction', 0)

        return min(bonus / 10, 1.0)

    # ==========================================================
    # AI REASONING
    # ==========================================================

    def _generate_result_reasoning(
        self,
        query: str,
        hotel_data: Dict,
        amenities: List[str],
        attractions: List[Dict],
        similarity_score: float
    ) -> str:
        """
        Generate explanation for ranking.
        """

        reasons = []

        if similarity_score > 0.8:
            reasons.append(
                "excellent semantic match"
            )

        elif similarity_score > 0.6:
            reasons.append(
                "strong semantic relevance"
            )

        hotel_rating = hotel_data.get(
            'google_rating',
            hotel_data.get('star_rating')
        )

        if hotel_rating and hotel_rating >= 4.5:
            reasons.append(
                "high guest ratings"
            )

        if len(amenities) >= 10:
            reasons.append(
                "wide range of amenities"
            )

        if len(attractions) >= 15:
            reasons.append(
                "many nearby attractions"
            )

        if not reasons:
            reasons.append(
                "good overall relevance"
            )

        return ", ".join(reasons)

    # ==========================================================
    # TRAVEL SUMMARY
    # ==========================================================

    def _generate_travel_summary(
        self,
        hotel_data: Dict,
        amenities: List[str],
        attractions: List[Dict]
    ) -> str:
        """
        Generate concise AI travel summary.
        """

        hotel_name = hotel_data.get(
            'name',
            'Hotel'
        )

        city = hotel_data.get(
            'city',
            ''
        )

        rating = hotel_data.get(
            'google_rating',
            hotel_data.get('star_rating')
        )

        top_amenities = ", ".join(
            amenities[:5]
        )

        attraction_count = len(attractions)

        summary = (
            f"{hotel_name} in {city} "
            f"has a rating of {rating}. "
            f"Top amenities include "
            f"{top_amenities}. "
            f"There are {attraction_count} "
            f"nearby attractions."
        )

        return summary