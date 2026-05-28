# """
# ChromaDB manager for Marriott Hotel AgenticAI System.
# Handles vector embeddings storage and semantic search operations.
# """
# import chromadb
# from chromadb.config import Settings
# from typing import List, Dict, Any, Optional
# from pathlib import Path
# from config.settings import CHROMA_DB_PATH, EMBEDDING_DIMENSION
# from utils.logger import setup_logger

# logger = setup_logger(__name__)


# class ChromaManager:
#     """Manages ChromaDB operations for hotel embeddings and semantic search."""
    
#     COLLECTION_NAME = "marriott_hotels_embeddings"
    
#     def __init__(self, db_path: Path = CHROMA_DB_PATH):
#         """
#         Initialize ChromaDB manager.
        
#         Args:
#             db_path: Path to ChromaDB storage directory
#         """
#         self.db_path = db_path
#         self.db_path.mkdir(parents=True, exist_ok=True)
        
#         # Initialize ChromaDB client
#         self.client = chromadb.PersistentClient(
#             path=str(self.db_path),
#             settings=Settings(
#                 anonymized_telemetry=False,
#                 allow_reset=True
#             )
#         )
        
#         # Get or create collection
#         self.collection = self._get_or_create_collection()
#         logger.info(f"ChromaDB initialized at {self.db_path}")
    
#     def _get_or_create_collection(self):
#         """
#         Get existing collection or create new one.
        
#         Returns:
#             chromadb.Collection: The embeddings collection
#         """
#         try:
#             collection = self.client.get_collection(name=self.COLLECTION_NAME)
#             logger.info(f"Loaded existing collection: {self.COLLECTION_NAME}")
#         except Exception:
#             collection = self.client.create_collection(
#                 name=self.COLLECTION_NAME,
#                 metadata={"description": "Marriott hotel embeddings for semantic search"}
#             )
#             logger.info(f"Created new collection: {self.COLLECTION_NAME}")
        
#         return collection
    
#     def add_hotel_embedding(
#         self,
#         hotel_id: str,
#         embedding: List[float],
#         metadata: Dict[str, Any],
#         document: str
#     ) -> bool:
#         """
#         Add a hotel embedding to the collection.
        
#         Args:
#             hotel_id: Unique hotel identifier
#             embedding: 384-dimensional embedding vector
#             metadata: Hotel metadata (name, city, amenities, etc.)
#             document: Combined text used for embedding generation
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             if len(embedding) != EMBEDDING_DIMENSION:
#                 logger.error(f"Invalid embedding dimension: {len(embedding)} (expected {EMBEDDING_DIMENSION})")
#                 return False
            
#             self.collection.add(
#                 ids=[hotel_id],
#                 embeddings=[embedding],
#                 metadatas=[metadata],
#                 documents=[document]
#             )
#             logger.debug(f"Added embedding for hotel: {metadata.get('name', hotel_id)}")
#             return True
#         except Exception as e:
#             logger.error(f"Failed to add embedding for hotel {hotel_id}: {e}")
#             return False
    
#     def add_batch_embeddings(
#         self,
#         hotel_ids: List[str],
#         embeddings: List[List[float]],
#         metadatas: List[Dict[str, Any]],
#         documents: List[str]
#     ) -> bool:
#         """
#         Add multiple hotel embeddings in batch.
        
#         Args:
#             hotel_ids: List of hotel identifiers
#             embeddings: List of embedding vectors
#             metadatas: List of metadata dictionaries
#             documents: List of document texts
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             if not (len(hotel_ids) == len(embeddings) == len(metadatas) == len(documents)):
#                 logger.error("Batch data length mismatch")
#                 return False
            
#             # Validate embedding dimensions
#             for i, emb in enumerate(embeddings):
#                 if len(emb) != EMBEDDING_DIMENSION:
#                     logger.error(f"Invalid embedding dimension at index {i}: {len(emb)}")
#                     return False
            
#             self.collection.add(
#                 ids=hotel_ids,
#                 embeddings=embeddings,
#                 metadatas=metadatas,
#                 documents=documents
#             )
#             logger.info(f"Added {len(hotel_ids)} embeddings in batch")
#             return True
#         except Exception as e:
#             logger.error(f"Failed to add batch embeddings: {e}")
#             return False
    
#     def search_similar(
#         self,
#         query_embedding: List[float],
#         n_results: int = 10,
#         filters: Optional[Dict[str, Any]] = None
#     ) -> Dict[str, Any]:
#         """
#         Search for similar hotels using vector similarity.
        
#         Args:
#             query_embedding: Query embedding vector
#             n_results: Number of results to return
#             filters: Optional metadata filters (e.g., {"city": "Mumbai"})
            
#         Returns:
#             Dictionary containing search results with ids, distances, and metadata
#         """
#         try:
#             if len(query_embedding) != EMBEDDING_DIMENSION:
#                 logger.error(f"Invalid query embedding dimension: {len(query_embedding)}")
#                 return {"ids": [], "distances": [], "metadatas": [], "documents": []}
            
#             where_clause = filters if filters else None
            
#             results = self.collection.query(
#                 query_embeddings=[query_embedding],
#                 n_results=n_results,
#                 where=where_clause
#             )
            
#             logger.debug(f"Found {len(results['ids'][0])} similar hotels")
#             return {
#                 "ids": results['ids'][0],
#                 "distances": results['distances'][0],
#                 "metadatas": results['metadatas'][0],
#                 "documents": results['documents'][0]
#             }
#         except Exception as e:
#             logger.error(f"Failed to search similar hotels: {e}")
#             return {"ids": [], "distances": [], "metadatas": [], "documents": []}
    
#     def get_hotel_embedding(self, hotel_id: str) -> Optional[Dict[str, Any]]:
#         """
#         Retrieve a specific hotel's embedding and metadata.
        
#         Args:
#             hotel_id: Hotel identifier
            
#         Returns:
#             Dictionary containing embedding data or None if not found
#         """
#         try:
#             results = self.collection.get(
#                 ids=[hotel_id],
#                 include=["embeddings", "metadatas", "documents"]
#             )
            
#             if results['ids']:
#                 return {
#                     "id": results['ids'][0],
#                     "embedding": results['embeddings'][0],
#                     "metadata": results['metadatas'][0],
#                     "document": results['documents'][0]
#                 }
#             return None
#         except Exception as e:
#             logger.error(f"Failed to retrieve embedding for hotel {hotel_id}: {e}")
#             return None
    
#     def update_hotel_embedding(
#         self,
#         hotel_id: str,
#         embedding: Optional[List[float]] = None,
#         metadata: Optional[Dict[str, Any]] = None,
#         document: Optional[str] = None
#     ) -> bool:
#         """
#         Update an existing hotel embedding.
        
#         Args:
#             hotel_id: Hotel identifier
#             embedding: New embedding vector (optional)
#             metadata: New metadata (optional)
#             document: New document text (optional)
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             update_data = {"ids": [hotel_id]}
            
#             if embedding is not None:
#                 if len(embedding) != EMBEDDING_DIMENSION:
#                     logger.error(f"Invalid embedding dimension: {len(embedding)}")
#                     return False
#                 update_data["embeddings"] = [embedding]
            
#             if metadata is not None:
#                 update_data["metadatas"] = [metadata]
            
#             if document is not None:
#                 update_data["documents"] = [document]
            
#             self.collection.update(**update_data)
#             logger.debug(f"Updated embedding for hotel: {hotel_id}")
#             return True
#         except Exception as e:
#             logger.error(f"Failed to update embedding for hotel {hotel_id}: {e}")
#             return False
    
#     def delete_hotel_embedding(self, hotel_id: str) -> bool:
#         """
#         Delete a hotel embedding.
        
#         Args:
#             hotel_id: Hotel identifier
            
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             self.collection.delete(ids=[hotel_id])
#             logger.debug(f"Deleted embedding for hotel: {hotel_id}")
#             return True
#         except Exception as e:
#             logger.error(f"Failed to delete embedding for hotel {hotel_id}: {e}")
#             return False
    
#     def get_collection_count(self) -> int:
#         """
#         Get the total number of embeddings in the collection.
        
#         Returns:
#             Number of embeddings
#         """
#         try:
#             return self.collection.count()
#         except Exception as e:
#             logger.error(f"Failed to get collection count: {e}")
#             return 0
    
#     def reset_collection(self) -> bool:
#         """
#         Delete all embeddings and reset the collection.
        
#         Returns:
#             True if successful, False otherwise
#         """
#         try:
#             self.client.delete_collection(name=self.COLLECTION_NAME)
#             self.collection = self._get_or_create_collection()
#             logger.warning("Collection reset - all embeddings deleted")
#             return True
#         except Exception as e:
#             logger.error(f"Failed to reset collection: {e}")
#             return False
    
#     def get_all_hotel_ids(self) -> List[str]:
#         """
#         Get all hotel IDs in the collection.
        
#         Returns:
#             List of hotel identifiers
#         """
#         try:
#             results = self.collection.get(include=[])
#             return results['ids']
#         except Exception as e:
#             logger.error(f"Failed to retrieve hotel IDs: {e}")
#             return []
    
#     def search_by_metadata(
#         self,
#         filters: Dict[str, Any],
#         n_results: int = 10
#     ) -> List[Dict[str, Any]]:
#         """
#         Search hotels by metadata filters only (no embedding query).
        
#         Args:
#             filters: Metadata filters (e.g., {"city": "Mumbai", "category": "luxury"})
#             n_results: Maximum number of results
            
#         Returns:
#             List of matching hotel data
#         """
#         try:
#             results = self.collection.get(
#                 where=filters,
#                 limit=n_results,
#                 include=["metadatas", "documents"]
#             )
            
#             return [
#                 {
#                     "id": results['ids'][i],
#                     "metadata": results['metadatas'][i],
#                     "document": results['documents'][i]
#                 }
#                 for i in range(len(results['ids']))
#             ]
#         except Exception as e:
#             logger.error(f"Failed to search by metadata: {e}")
#             return []

"""
ChromaDB manager for Marriott Hotel AgenticAI System.
Handles vector embeddings storage and semantic search operations.
"""

import chromadb
import json

from chromadb.config import Settings
from typing import List, Dict, Any, Optional
from pathlib import Path

from config.settings import CHROMA_DB_PATH, EMBEDDING_DIMENSION
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ChromaManager:
    """Manages ChromaDB operations for hotel embeddings and semantic search."""

    COLLECTION_NAME = "marriott_hotels_embeddings"

    def __init__(self, db_path: Path = CHROMA_DB_PATH):
        """
        Initialize ChromaDB manager.

        Args:
            db_path: Path to ChromaDB storage directory
        """

        self.db_path = db_path
        self.db_path.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(self.db_path),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        self.collection = self._get_or_create_collection()

        logger.info(f"ChromaDB initialized at {self.db_path}")

    def _get_or_create_collection(self):
        """
        Get existing collection or create new collection.
        """

        try:
            collection = self.client.get_collection(
                name=self.COLLECTION_NAME
            )

            logger.info(
                f"Loaded existing collection: {self.COLLECTION_NAME}"
            )

        except Exception:
            collection = self.client.create_collection(
                name=self.COLLECTION_NAME,
                metadata={
                    "description": (
                        "Marriott hotel embeddings "
                        "for semantic travel search"
                    )
                }
            )

            logger.info(
                f"Created new collection: {self.COLLECTION_NAME}"
            )

        return collection

    def _sanitize_metadata(
        self,
        metadata: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Convert unsupported metadata types into Chroma-safe values.
        """

        sanitized = {}

        for key, value in metadata.items():

            if value is None:
                continue

            if isinstance(value, (str, int, float, bool)):
                sanitized[key] = value

            elif isinstance(value, list):
                sanitized[key] = json.dumps(value)

            elif isinstance(value, dict):
                sanitized[key] = json.dumps(value)

            else:
                sanitized[key] = str(value)

        return sanitized

    def add_hotel_embedding(
        self,
        hotel_id: str,
        embedding: List[float],
        metadata: Dict[str, Any],
        document: str
    ) -> bool:
        """
        Add single hotel embedding.
        """

        try:

            if len(embedding) != EMBEDDING_DIMENSION:
                logger.error(
                    f"Invalid embedding dimension: "
                    f"{len(embedding)} "
                    f"(expected {EMBEDDING_DIMENSION})"
                )
                return False

            metadata = self._sanitize_metadata(metadata)

            existing = self.collection.get(ids=[hotel_id])

            if existing["ids"]:
                logger.info(
                    f"Hotel embedding already exists. Updating: {hotel_id}"
                )

                self.collection.update(
                    ids=[hotel_id],
                    embeddings=[embedding],
                    metadatas=[metadata],
                    documents=[document]
                )

            else:
                self.collection.add(
                    ids=[hotel_id],
                    embeddings=[embedding],
                    metadatas=[metadata],
                    documents=[document]
                )

            logger.debug(
                f"Stored embedding for hotel: "
                f"{metadata.get('name', hotel_id)}"
            )

            return True

        except Exception as e:
            logger.error(
                f"Failed to add embedding for hotel "
                f"{hotel_id}: {e}"
            )
            return False

    def add_batch_embeddings(
        self,
        hotel_ids: List[str],
        embeddings: List[List[float]],
        metadatas: List[Dict[str, Any]],
        documents: List[str]
    ) -> bool:
        """
        Add multiple hotel embeddings.
        """

        try:

            if not (
                len(hotel_ids)
                == len(embeddings)
                == len(metadatas)
                == len(documents)
            ):
                logger.error("Batch data length mismatch")
                return False

            for i, emb in enumerate(embeddings):

                if len(emb) != EMBEDDING_DIMENSION:
                    logger.error(
                        f"Invalid embedding dimension "
                        f"at index {i}: {len(emb)}"
                    )
                    return False

            sanitized_metadatas = [
                self._sanitize_metadata(m)
                for m in metadatas
            ]

            existing = self.collection.get(ids=hotel_ids)

            existing_ids = set(existing["ids"])

            new_ids = []
            new_embeddings = []
            new_metadatas = []
            new_documents = []

            update_ids = []
            update_embeddings = []
            update_metadatas = []
            update_documents = []

            for i, hotel_id in enumerate(hotel_ids):

                if hotel_id in existing_ids:

                    update_ids.append(hotel_id)
                    update_embeddings.append(embeddings[i])
                    update_metadatas.append(
                        sanitized_metadatas[i]
                    )
                    update_documents.append(documents[i])

                else:

                    new_ids.append(hotel_id)
                    new_embeddings.append(embeddings[i])
                    new_metadatas.append(
                        sanitized_metadatas[i]
                    )
                    new_documents.append(documents[i])

            if new_ids:

                self.collection.add(
                    ids=new_ids,
                    embeddings=new_embeddings,
                    metadatas=new_metadatas,
                    documents=new_documents
                )

                logger.info(
                    f"Added {len(new_ids)} new embeddings"
                )

            if update_ids:

                self.collection.update(
                    ids=update_ids,
                    embeddings=update_embeddings,
                    metadatas=update_metadatas,
                    documents=update_documents
                )

                logger.info(
                    f"Updated {len(update_ids)} embeddings"
                )

            return True

        except Exception as e:
            logger.error(
                f"Failed to add batch embeddings: {e}"
            )
            return False

    def search_similar(
        self,
        query_embedding: List[float],
        n_results: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Semantic similarity search.
        """

        try:

            if len(query_embedding) != EMBEDDING_DIMENSION:
                logger.error(
                    f"Invalid query embedding dimension: "
                    f"{len(query_embedding)}"
                )

                return {
                    "ids": [],
                    "distances": [],
                    "metadatas": [],
                    "documents": []
                }

            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=filters if filters else None,
                include=[
                    "metadatas",
                    "documents",
                    "distances"
                ]
            )

            ids = results.get("ids", [[]])[0]
            distances = results.get("distances", [[]])[0]
            metadatas = results.get("metadatas", [[]])[0]
            documents = results.get("documents", [[]])[0]

            logger.debug(
                f"Found {len(ids)} semantic matches"
            )

            return {
                "ids": ids,
                "distances": distances,
                "metadatas": metadatas,
                "documents": documents
            }

        except Exception as e:
            logger.error(
                f"Failed semantic search: {e}"
            )

            return {
                "ids": [],
                "distances": [],
                "metadatas": [],
                "documents": []
            }

    def get_hotel_embedding(
        self,
        hotel_id: str
    ) -> Optional[Dict[str, Any]]:
        """
        Retrieve hotel embedding.
        """

        try:

            results = self.collection.get(
                ids=[hotel_id],
                include=[
                    "embeddings",
                    "metadatas",
                    "documents"
                ]
            )

            if not results["ids"]:
                return None

            return {
                "id": results["ids"][0],
                "embedding": results["embeddings"][0],
                "metadata": results["metadatas"][0],
                "document": results["documents"][0]
            }

        except Exception as e:
            logger.error(
                f"Failed retrieving embedding "
                f"for {hotel_id}: {e}"
            )
            return None

    def update_hotel_embedding(
        self,
        hotel_id: str,
        embedding: Optional[List[float]] = None,
        metadata: Optional[Dict[str, Any]] = None,
        document: Optional[str] = None
    ) -> bool:
        """
        Update hotel embedding.
        """

        try:

            update_data = {
                "ids": [hotel_id]
            }

            if embedding is not None:

                if len(embedding) != EMBEDDING_DIMENSION:
                    logger.error(
                        f"Invalid embedding dimension: "
                        f"{len(embedding)}"
                    )
                    return False

                update_data["embeddings"] = [embedding]

            if metadata is not None:
                update_data["metadatas"] = [
                    self._sanitize_metadata(metadata)
                ]

            if document is not None:
                update_data["documents"] = [document]

            self.collection.update(**update_data)

            logger.debug(
                f"Updated hotel embedding: {hotel_id}"
            )

            return True

        except Exception as e:
            logger.error(
                f"Failed to update embedding "
                f"for {hotel_id}: {e}"
            )
            return False

    def delete_hotel_embedding(
        self,
        hotel_id: str
    ) -> bool:
        """
        Delete hotel embedding.
        """

        try:

            self.collection.delete(ids=[hotel_id])

            logger.debug(
                f"Deleted embedding: {hotel_id}"
            )

            return True

        except Exception as e:
            logger.error(
                f"Failed deleting embedding "
                f"for {hotel_id}: {e}"
            )
            return False

    def get_collection_count(self) -> int:
        """
        Number of embeddings.
        """

        try:
            return self.collection.count()

        except Exception as e:
            logger.error(
                f"Failed getting collection count: {e}"
            )
            return 0

    def reset_collection(self) -> bool:
        """
        Reset all embeddings.
        """

        try:

            self.client.delete_collection(
                name=self.COLLECTION_NAME
            )

            self.collection = self._get_or_create_collection()

            logger.warning(
                "Chroma collection reset"
            )

            return True

        except Exception as e:
            logger.error(
                f"Failed resetting collection: {e}"
            )
            return False

    def get_all_hotel_ids(self) -> List[str]:
        """
        Retrieve all hotel ids.
        """

        try:

            results = self.collection.get(include=[])

            return results["ids"]

        except Exception as e:
            logger.error(
                f"Failed retrieving hotel ids: {e}"
            )
            return []

    def search_by_metadata(
        self,
        filters: Dict[str, Any],
        n_results: int = 10
    ) -> List[Dict[str, Any]]:
        """
        Metadata-only search.
        """

        try:

            results = self.collection.get(
                where=filters,
                limit=n_results,
                include=[
                    "metadatas",
                    "documents"
                ]
            )

            output = []

            for i in range(len(results["ids"])):

                output.append({
                    "id": results["ids"][i],
                    "metadata": results["metadatas"][i],
                    "document": results["documents"][i]
                })

            return output

        except Exception as e:
            logger.error(
                f"Metadata search failed: {e}"
            )
            return []