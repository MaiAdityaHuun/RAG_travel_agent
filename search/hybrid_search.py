# """
# Hybrid search combining semantic and keyword-based approaches.
# Provides comprehensive search with relevance ranking.
# """
# from typing import List, Dict, Any, Optional
# from database.sqlite_manager import SQLiteManager
# from search.semantic_search import SemanticSearch
# from utils.logger import setup_logger
# from config.settings import DEFAULT_SEARCH_RESULTS

# logger = setup_logger(__name__)


# class HybridSearch:
#     """Combines semantic and keyword search for optimal results."""
    
#     def __init__(
#         self,
#         semantic_search: SemanticSearch,
#         sqlite_manager: SQLiteManager
#     ):
#         """
#         Initialize hybrid search.
        
#         Args:
#             semantic_search: Semantic search instance
#             sqlite_manager: SQLite manager instance
#         """
#         self.semantic = semantic_search
#         self.sqlite = sqlite_manager
#         logger.info("Hybrid search initialized")
    
#     def search(
#         self,
#         query: str,
#         n_results: int = DEFAULT_SEARCH_RESULTS,
#         filters: Optional[Dict[str, Any]] = None,
#         semantic_weight: float = 0.7,
#         keyword_weight: float = 0.3
#     ) -> List[Dict[str, Any]]:
#         """
#         Perform hybrid search combining semantic and keyword approaches.
        
#         Args:
#             query: Search query
#             n_results: Number of results to return
#             filters: Optional filters (city, state, category, min_rating)
#             semantic_weight: Weight for semantic search scores (0-1)
#             keyword_weight: Weight for keyword search scores (0-1)
            
#         Returns:
#             List of ranked hotel results
#         """
#         try:
#             logger.info(f"Hybrid search query: '{query}'")
            
#             # Perform semantic search
#             semantic_results = self.semantic.search(
#                 query=query,
#                 n_results=n_results * 2,  # Get more results for merging
#                 filters=self._convert_filters_for_chroma(filters) if filters else None
#             )
            
#             # Perform keyword search
#             keyword_results = self._keyword_search(query, filters, n_results * 2)
            
#             # Merge and rank results
#             merged_results = self._merge_and_rank(
#                 semantic_results,
#                 keyword_results,
#                 semantic_weight,
#                 keyword_weight
#             )
            
#             # Return top N results
#             final_results = merged_results[:n_results]
#             logger.info(f"Hybrid search returned {len(final_results)} results")
            
#             return final_results
            
#         except Exception as e:
#             logger.error(f"Hybrid search failed: {e}")
#             return []
    
#     def _keyword_search(
#         self,
#         query: str,
#         filters: Optional[Dict[str, Any]],
#         n_results: int
#     ) -> List[Dict[str, Any]]:
#         """
#         Perform keyword-based search on SQLite.
        
#         Args:
#             query: Search query
#             filters: Optional filters
#             n_results: Number of results
            
#         Returns:
#             List of hotel results with keyword scores
#         """
#         try:
#             # Extract keywords from query
#             keywords = query.lower().split()
            
#             # Build filter criteria
#             search_filters = filters.copy() if filters else {}
            
#             # Search hotels
#             hotels = self.sqlite.search_hotels(search_filters)
            
#             # Score hotels based on keyword matches
#             scored_results = []
#             for hotel in hotels:
#                 score = self._calculate_keyword_score(hotel, keywords)
#                 if score > 0:
#                     scored_results.append({
#                         'hotel': hotel,
#                         'keyword_score': score,
#                         'amenities': self.sqlite.get_hotel_amenities(hotel['hotel_id']),
#                         'nearby_attractions': self.sqlite.get_hotel_attractions(hotel['hotel_id'])[:5]
#                     })
            
#             # Sort by score
#             scored_results.sort(key=lambda x: x['keyword_score'], reverse=True)
            
#             return scored_results[:n_results]
            
#         except Exception as e:
#             logger.error(f"Keyword search failed: {e}")
#             return []
    
#     def _calculate_keyword_score(self, hotel: Dict[str, Any], keywords: List[str]) -> float:
#         """
#         Calculate keyword match score for a hotel.
        
#         Args:
#             hotel: Hotel data dictionary
#             keywords: List of search keywords
            
#         Returns:
#             Keyword match score
#         """
#         score = 0.0
        
#         # Searchable fields with weights
#         fields = {
#             'name': 3.0,
#             'description': 2.0,
#             'city': 2.5,
#             'state': 1.5,
#             'brand': 2.0,
#             'category': 1.5,
#             'address': 1.0
#         }
        
#         for field, weight in fields.items():
#             field_value = str(hotel.get(field, '')).lower()
#             for keyword in keywords:
#                 if keyword in field_value:
#                     score += weight
        
#         return score
    
#     def _merge_and_rank(
#         self,
#         semantic_results: List[Dict[str, Any]],
#         keyword_results: List[Dict[str, Any]],
#         semantic_weight: float,
#         keyword_weight: float
#     ) -> List[Dict[str, Any]]:
#         """
#         Merge and rank results from both search methods.
        
#         Args:
#             semantic_results: Results from semantic search
#             keyword_results: Results from keyword search
#             semantic_weight: Weight for semantic scores
#             keyword_weight: Weight for keyword scores
            
#         Returns:
#             Merged and ranked results
#         """
#         # Create a map of hotel_id to combined scores
#         hotel_scores = {}
        
#         # Add semantic results
#         for result in semantic_results:
#             hotel_id = result['hotel']['hotel_id']
#             semantic_score = result.get('similarity_score', 0)
#             hotel_scores[hotel_id] = {
#                 'hotel': result['hotel'],
#                 'semantic_score': semantic_score,
#                 'keyword_score': 0,
#                 'amenities': result.get('amenities', []),
#                 'nearby_attractions': result.get('nearby_attractions', [])
#             }
        
#         # Add/update with keyword results
#         max_keyword_score = max([r.get('keyword_score', 1) for r in keyword_results], default=1)
        
#         for result in keyword_results:
#             hotel_id = result['hotel']['hotel_id']
#             # Normalize keyword score to 0-1 range
#             normalized_keyword_score = result.get('keyword_score', 0) / max_keyword_score
            
#             if hotel_id in hotel_scores:
#                 hotel_scores[hotel_id]['keyword_score'] = normalized_keyword_score
#             else:
#                 hotel_scores[hotel_id] = {
#                     'hotel': result['hotel'],
#                     'semantic_score': 0,
#                     'keyword_score': normalized_keyword_score,
#                     'amenities': result.get('amenities', []),
#                     'nearby_attractions': result.get('nearby_attractions', [])
#                 }
        
#         # Calculate combined scores
#         ranked_results = []
#         for hotel_id, data in hotel_scores.items():
#             combined_score = (
#                 data['semantic_score'] * semantic_weight +
#                 data['keyword_score'] * keyword_weight
#             )
            
#             ranked_results.append({
#                 'hotel': data['hotel'],
#                 'combined_score': round(combined_score, 4),
#                 'semantic_score': round(data['semantic_score'], 4),
#                 'keyword_score': round(data['keyword_score'], 4),
#                 'amenities': data['amenities'],
#                 'nearby_attractions': data['nearby_attractions']
#             })
        
#         # Sort by combined score
#         ranked_results.sort(key=lambda x: x['combined_score'], reverse=True)
        
#         return ranked_results
    
#     def _convert_filters_for_chroma(self, filters: Dict[str, Any]) -> Dict[str, Any]:
#         """
#         Convert SQLite filters to ChromaDB metadata filters.
        
#         Args:
#             filters: SQLite-style filters
            
#         Returns:
#             ChromaDB-compatible filters
#         """
#         chroma_filters = {}
        
#         if 'city' in filters:
#             chroma_filters['city'] = filters['city']
        
#         if 'state' in filters:
#             chroma_filters['state'] = filters['state']
        
#         if 'category' in filters:
#             chroma_filters['category'] = filters['category']
        
#         if 'brand' in filters:
#             chroma_filters['brand'] = filters['brand']
        
#         return chroma_filters
    
#     def search_near_attraction(
#         self,
#         attraction_name: str,
#         n_results: int = DEFAULT_SEARCH_RESULTS
#     ) -> List[Dict[str, Any]]:
#         """
#         Search hotels near a specific attraction.
        
#         Args:
#             attraction_name: Name of the attraction
#             n_results: Number of results to return
            
#         Returns:
#             List of nearby hotels
#         """
#         try:
#             query = f"hotels near {attraction_name}"
#             return self.search(query, n_results)
            
#         except Exception as e:
#             logger.error(f"Attraction-based search failed: {e}")
#             return []

"""
Hybrid search combining semantic and keyword-based approaches.
Provides comprehensive search with relevance ranking.
"""

import re
from typing import List, Dict, Any, Optional

from database.sqlite_manager import SQLiteManager
from search.semantic_search import SemanticSearch
from utils.logger import setup_logger
from config.settings import DEFAULT_SEARCH_RESULTS

logger = setup_logger(__name__)


class HybridSearch:
    """Combines semantic and keyword search for optimal results."""

    def __init__(
        self,
        semantic_search: SemanticSearch,
        sqlite_manager: SQLiteManager
    ):
        """
        Initialize hybrid search.

        Args:
            semantic_search: Semantic search instance
            sqlite_manager: SQLite manager instance
        """
        self.semantic = semantic_search
        self.sqlite = sqlite_manager
        logger.info("Hybrid search initialized")

    def search(
        self,
        query: str,
        n_results: int = DEFAULT_SEARCH_RESULTS,
        filters: Optional[Dict[str, Any]] = None,
        semantic_weight: float = 0.7,
        keyword_weight: float = 0.3
    ) -> List[Dict[str, Any]]:
        """
        Perform hybrid search combining semantic and keyword approaches.

        Args:
            query: Search query
            n_results: Number of results to return
            filters: Optional filters
            semantic_weight: Weight for semantic score
            keyword_weight: Weight for keyword score

        Returns:
            Ranked hotel results
        """
        try:
            logger.info(f"Hybrid search query: '{query}'")

            # -----------------------------
            # Semantic Search
            # -----------------------------
            semantic_results = self.semantic.search(
                query=query,
                n_results=n_results * 3,
                filters=self._convert_filters_for_chroma(filters) if filters else None
            )

            # -----------------------------
            # Keyword Search
            # -----------------------------
            keyword_results = self._keyword_search(
                query=query,
                filters=filters,
                n_results=n_results * 3
            )

            # -----------------------------
            # Merge + Rank
            # -----------------------------
            merged_results = self._merge_and_rank(
                semantic_results=semantic_results,
                keyword_results=keyword_results,
                semantic_weight=semantic_weight,
                keyword_weight=keyword_weight
            )

            # -----------------------------
            # Final reranking
            # -----------------------------
            reranked_results = self._rerank_results(
                query=query,
                results=merged_results
            )

            final_results = reranked_results[:n_results]

            logger.info(f"Hybrid search returned {len(final_results)} results")

            return final_results

        except Exception as e:
            logger.error(f"Hybrid search failed: {e}")
            return []

    def _keyword_search(
        self,
        query: str,
        filters: Optional[Dict[str, Any]],
        n_results: int
    ) -> List[Dict[str, Any]]:
        """
        Perform keyword-based search.

        Args:
            query: User query
            filters: Optional filters
            n_results: Number of results

        Returns:
            Keyword search results
        """
        try:
            keywords = self._extract_keywords(query)

            search_filters = filters.copy() if filters else {}

            hotels = self.sqlite.search_hotels(search_filters)

            scored_results = []

            for hotel in hotels:
                score = self._calculate_keyword_score(
                    hotel=hotel,
                    keywords=keywords
                )

                if score > 0:
                    hotel_id = hotel['hotel_id']

                    scored_results.append({
                        'hotel': hotel,
                        'keyword_score': score,
                        'amenities': self.sqlite.get_hotel_amenities(hotel_id),
                        'nearby_attractions': self.sqlite.get_hotel_attractions(hotel_id)[:10]
                    })

            scored_results.sort(
                key=lambda x: x['keyword_score'],
                reverse=True
            )

            logger.info(f"Keyword search found {len(scored_results)} results")

            return scored_results[:n_results]

        except Exception as e:
            logger.error(f"Keyword search failed: {e}")
            return []

    def _extract_keywords(self, query: str) -> List[str]:
        """
        Extract meaningful keywords from query.

        Args:
            query: Search query

        Returns:
            List of cleaned keywords
        """
        stop_words = {
            'hotel', 'hotels', 'near', 'with', 'in', 'at',
            'for', 'the', 'a', 'an', 'and', 'or', 'to',
            'best', 'good', 'nice', 'stay'
        }

        words = re.findall(r'\w+', query.lower())

        keywords = [
            word for word in words
            if len(word) > 2 and word not in stop_words
        ]

        return keywords

    def _calculate_keyword_score(
        self,
        hotel: Dict[str, Any],
        keywords: List[str]
    ) -> float:
        """
        Calculate keyword relevance score.

        Args:
            hotel: Hotel dictionary
            keywords: Query keywords

        Returns:
            Relevance score
        """
        score = 0.0

        searchable_fields = {
            'name': 4.0,
            'description': 3.5,
            'city': 2.5,
            'state': 2.0,
            'brand': 3.0,
            'category': 2.0,
            'address': 1.5,
            'property_type': 2.5,
            'location_summary': 2.5,
            'review_summary': 3.5,
            'attraction_summary': 3.0,
            'top_positive_keywords': 4.0
        }

        for field, weight in searchable_fields.items():
            field_value = str(hotel.get(field, '')).lower()

            for keyword in keywords:
                if keyword in field_value:
                    score += weight

                    # exact phrase bonus
                    if f" {keyword} " in f" {field_value} ":
                        score += weight * 0.5

        # Rating boost
        rating = hotel.get('star_rating') or 0
        review_count = hotel.get('review_count') or 0

        score += min(float(rating), 5.0) * 0.2
        score += min(review_count / 100.0, 2.0)

        return round(score, 4)

    def _merge_and_rank(
        self,
        semantic_results: List[Dict[str, Any]],
        keyword_results: List[Dict[str, Any]],
        semantic_weight: float,
        keyword_weight: float
    ) -> List[Dict[str, Any]]:
        """
        Merge semantic + keyword results.

        Args:
            semantic_results: Semantic results
            keyword_results: Keyword results
            semantic_weight: Semantic weight
            keyword_weight: Keyword weight

        Returns:
            Ranked merged results
        """
        hotel_scores = {}

        # -----------------------------
        # Add semantic results
        # -----------------------------
        for result in semantic_results:
            hotel_id = result['hotel']['hotel_id']

            hotel_scores[hotel_id] = {
                'hotel': result['hotel'],
                'semantic_score': result.get('similarity_score', 0.0),
                'keyword_score': 0.0,
                'amenities': result.get('amenities', []),
                'nearby_attractions': result.get('nearby_attractions', []),
                'metadata': result.get('metadata', {})
            }

        # -----------------------------
        # Normalize keyword scores
        # -----------------------------
        max_keyword_score = max(
            [r.get('keyword_score', 1.0) for r in keyword_results],
            default=1.0
        )

        # -----------------------------
        # Add keyword results
        # -----------------------------
        for result in keyword_results:
            hotel_id = result['hotel']['hotel_id']

            normalized_keyword_score = (
                result.get('keyword_score', 0.0) / max_keyword_score
            )

            if hotel_id in hotel_scores:
                hotel_scores[hotel_id]['keyword_score'] = normalized_keyword_score

            else:
                hotel_scores[hotel_id] = {
                    'hotel': result['hotel'],
                    'semantic_score': 0.0,
                    'keyword_score': normalized_keyword_score,
                    'amenities': result.get('amenities', []),
                    'nearby_attractions': result.get('nearby_attractions', []),
                    'metadata': {}
                }

        # -----------------------------
        # Final combined score
        # -----------------------------
        ranked_results = []

        for hotel_id, data in hotel_scores.items():

            hotel = data['hotel']

            combined_score = (
                data['semantic_score'] * semantic_weight +
                data['keyword_score'] * keyword_weight
            )

            # -----------------------------
            # Additional quality boosts
            # -----------------------------
            rating = hotel.get('star_rating') or 0
            review_count = hotel.get('review_count') or 0

            rating_boost = min(float(rating) / 5.0, 1.0) * 0.08
            popularity_boost = min(review_count / 1000.0, 1.0) * 0.05

            combined_score += rating_boost
            combined_score += popularity_boost

            ranked_results.append({
                'hotel': hotel,
                'combined_score': round(combined_score, 4),
                'semantic_score': round(data['semantic_score'], 4),
                'keyword_score': round(data['keyword_score'], 4),
                'amenities': data['amenities'],
                'nearby_attractions': data['nearby_attractions'],
                'metadata': data['metadata']
            })

        ranked_results.sort(
            key=lambda x: x['combined_score'],
            reverse=True
        )

        return ranked_results

    def _rerank_results(
        self,
        query: str,
        results: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Lightweight reranker.

        Adds boosts for:
        - attraction matches
        - amenity matches
        - luxury/business/family intent
        """

        query_lower = query.lower()

        luxury_terms = {
            'luxury', 'premium', '5 star',
            'five star', 'resort', 'spa'
        }

        business_terms = {
            'business', 'conference',
            'meeting', 'work'
        }

        family_terms = {
            'family', 'kids', 'children'
        }

        beach_terms = {
            'beach', 'sea', 'ocean'
        }

        for result in results:

            hotel = result['hotel']

            rerank_boost = 0.0

            text_blob = " ".join([
                str(hotel.get('description', '')),
                str(hotel.get('review_summary', '')),
                str(hotel.get('location_summary', '')),
                str(hotel.get('attraction_summary', ''))
            ]).lower()

            # Luxury intent
            if any(term in query_lower for term in luxury_terms):
                if any(term in text_blob for term in luxury_terms):
                    rerank_boost += 0.08

            # Business intent
            if any(term in query_lower for term in business_terms):
                if 'business' in text_blob or 'conference' in text_blob:
                    rerank_boost += 0.07

            # Family intent
            if any(term in query_lower for term in family_terms):
                if 'family' in text_blob or 'kids' in text_blob:
                    rerank_boost += 0.07

            # Beach intent
            if any(term in query_lower for term in beach_terms):
                if 'beach' in text_blob:
                    rerank_boost += 0.08

            # Amenity match boost
            amenities = " ".join(result.get('amenities', [])).lower()

            for keyword in query_lower.split():
                if keyword in amenities:
                    rerank_boost += 0.015

            result['combined_score'] += rerank_boost
            result['combined_score'] = round(result['combined_score'], 4)

        results.sort(
            key=lambda x: x['combined_score'],
            reverse=True
        )

        return results

    def _convert_filters_for_chroma(
        self,
        filters: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Convert filters for ChromaDB.

        Args:
            filters: Filter dictionary

        Returns:
            Chroma-compatible filters
        """
        chroma_filters = {}

        if 'city' in filters:
            chroma_filters['city'] = filters['city']

        if 'state' in filters:
            chroma_filters['state'] = filters['state']

        if 'category' in filters:
            chroma_filters['category'] = filters['category']

        if 'brand' in filters:
            chroma_filters['brand'] = filters['brand']

        if 'property_type' in filters:
            chroma_filters['property_type'] = filters['property_type']

        return chroma_filters

    def search_near_attraction(
        self,
        attraction_name: str,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search hotels near attraction.

        Args:
            attraction_name: Attraction name
            n_results: Number of results

        Returns:
            Ranked hotel results
        """
        try:
            query = f"hotels near {attraction_name}"

            return self.search(
                query=query,
                n_results=n_results
            )

        except Exception as e:
            logger.error(f"Attraction-based search failed: {e}")
            return []

    def search_luxury_hotels(
        self,
        city: Optional[str] = None,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search luxury hotels.

        Args:
            city: Optional city
            n_results: Number of results

        Returns:
            Hotel results
        """
        filters = {}

        if city:
            filters['city'] = city

        return self.search(
            query="luxury premium 5 star hotel with spa and fine dining",
            n_results=n_results,
            filters=filters
        )

    def search_family_hotels(
        self,
        city: Optional[str] = None,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search family-friendly hotels.
        """
        filters = {}

        if city:
            filters['city'] = city

        return self.search(
            query="family friendly hotel with pool kids activities spacious rooms",
            n_results=n_results,
            filters=filters
        )

    def search_business_hotels(
        self,
        city: Optional[str] = None,
        n_results: int = DEFAULT_SEARCH_RESULTS
    ) -> List[Dict[str, Any]]:
        """
        Search business hotels.
        """
        filters = {}

        if city:
            filters['city'] = city

        return self.search(
            query="business hotel with conference rooms meeting facilities wifi workspace",
            n_results=n_results,
            filters=filters
        )