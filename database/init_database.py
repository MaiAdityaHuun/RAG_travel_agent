"""
Database initialization script.
Creates schemas and validates database setup.
"""
from database.sqlite_manager import SQLiteManager
from database.chroma_manager import ChromaManager
from utils.logger import setup_logger

logger = setup_logger(__name__)


def initialize_databases():
    """Initialize both SQLite and ChromaDB databases."""
    logger.info("Starting database initialization...")
    
    # Initialize SQLite
    logger.info("Initializing SQLite database...")
    sqlite_manager = SQLiteManager()
    sqlite_manager.create_schema()
    
    # Verify SQLite tables
    stats = sqlite_manager.get_statistics()
    logger.info(f"SQLite initialized - Tables created successfully")
    logger.info(f"Current statistics: {stats}")
    
    # Initialize ChromaDB
    logger.info("Initializing ChromaDB...")
    chroma_manager = ChromaManager()
    count = chroma_manager.get_collection_count()
    logger.info(f"ChromaDB initialized - Current embeddings count: {count}")
    
    logger.info("Database initialization complete!")
    return sqlite_manager, chroma_manager


if __name__ == "__main__":
    initialize_databases()