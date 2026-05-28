**Here’s a polished, GitHub-ready `README.md` with badges, clean layout, and copy-paste formatting.**

# Marriott Hotel Booking & Cancellation — AgenticAI (India)

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue)](#installation)
[![SQLite](https://img.shields.io/badge/Database-SQLite-lightgrey)](#database)
[![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-black)](#database)
[![Sentence%20Transformers](https://img.shields.io/badge/Embeddings-SentenceTransformers-orange)](#semantic--hybrid-search)
[![License: Educational](https://img.shields.io/badge/License-Educational-yellow)](#license)

An end-to-end AgenticAI system to **discover, scrape, normalize, store, and search Marriott hotels across India** using a **dual-database architecture (SQLite + ChromaDB)** with **semantic + hybrid search**.

---

## Table of Contents

- [Key Features](#key-features)
- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Google Places API Key Setup](#google-places-api-key-setup)
- [Usage](#usage)
  - [Complete Workflow](#complete-workflow)
  - [Individual Commands](#individual-commands)
  - [Search Examples](#search-examples)
- [Configuration](#configuration)
- [Database](#database)
- [Troubleshooting](#troubleshooting)
- [Performance Notes](#performance-notes)
- [Development](#development)
- [License](#license)
- [Acknowledgments](#acknowledgments)

---

## Key Features

- **Hotel Discovery**: Finds Marriott hotels across **30+ Indian cities** via **Google Places API**
- **Data Collection**: Scrapes hotel details, amenities, images, reviews, and nearby attractions
- **Dual Storage**:
  - **SQLite** for relational queries and structured data
  - **ChromaDB** for vector embeddings and similarity search
- **Semantic Search**: Natural-language search using sentence-transformers embeddings
- **Hybrid Search**: Combines semantic similarity + keyword scoring (default weighting **70/30**)
- **Attraction Mapping**: Detects and stores attractions within a configurable radius (default **5 km**)

---

## Architecture Overview

### Goal

Provide an automated pipeline from **discovery → enrichment → storage → embeddings → search**.

### Data Flow

1. **Discovery**: Google Places API → raw JSON
2. **Scraping**: Marriott + Places → detailed hotel data
3. **Normalization**: validation + cleanup → processed data
4. **Storage**: processed data → SQLite + ChromaDB
5. **Search**: query → embedding → vector similarity + keyword matching → ranked results

### Search Strategy

- **Hybrid (default)**: best overall relevance  
  - `semantic_weight = 0.7`  
  - `keyword_weight = 0.3`
- **Semantic-only**: best for conceptual queries (e.g., “luxury spa retreat”)

---

## Project Structure

```text
marriott-agentic-ai/
├── config/
│   ├── __init__.py
│   ├── settings.py              # Configuration constants
│   └── indian_cities.py          # City list for discovery
├── data/
│   ├── raw/                      # Raw scraped JSON
│   ├── processed/                # Normalized output
│   ├── marriott_hotels.db         # SQLite DB
│   └── chroma_embeddings/         # ChromaDB persistence
├── scrapers/
│   ├── __init__.py
│   ├── google_places.py
│   ├── marriott_scraper.py
│   ├── review_scraper.py
│   └── attraction_scraper.py
├── processors/
│   ├── __init__.py
│   ├── data_normalizer.py
│   ├── embedding_generator.py
│   ├── distance_calculator.py
│   └── batch_processor.py
├── database/
│   ├── __init__.py
│   ├── sqlite_manager.py
│   ├── chroma_manager.py
│   └── init_database.py
├── search/
│   ├── __init__.py
│   ├── semantic_search.py
│   └── hybrid_search.py
├── utils/
│   ├── __init__.py
│   ├── logger.py
│   ├── rate_limiter.py
│   └── validators.py
├── main.py                        # CLI orchestrator
├── requirements.txt
├── .env                           # environment variables (not committed)
└── README.md
```

---

## Installation

### Prerequisites

- **Python 3.8+**
- A **Google Places API key** (free tier is sufficient for moderate usage)

### Steps/Procedure

```bash
git clone <repository-url>
cd marriott-agentic-ai

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# edit .env and set GOOGLE_PLACES_API_KEY

python database/init_database.py
```

---

## Google Places API Key Setup

1. Open **Google Cloud Console**
2. Create/select a project
3. Enable:
   - **Places API**
   - **Maps JavaScript API** (if required by your setup)
4. Create credentials → **API Key**
5. Add to `.env`:
   ```env
   GOOGLE_PLACES_API_KEY=your_api_key_here
   ```
6. (Recommended) Restrict the key to Places API + your IP/app.

**Free tier note:** Google provides monthly credit; exact quotas vary—verify in the Console.

---

## Usage

### Complete Workflow

Run these in order:

```bash
# 1) Discover hotels across India (default: ~30 cities)
python main.py discover

# 2) Scrape detailed hotel info
python main.py scrape

# 3) Collect reviews + nearby attractions
python main.py attractions

# 4) Normalize and store into SQLite + ChromaDB-ready records
python main.py process

# 5) Generate embeddings for semantic search
python main.py embed

# 6) Search
python main.py search "luxury hotels with spa in Goa"
```

### Individual Commands

#### Discover (limit cities)

```bash
python main.py discover --limit 10
```

#### Search methods

```bash
# Hybrid search (default)
python main.py search "hotels near Juhu Beach"

# Semantic only
python main.py search "business hotels in Bangalore" --method semantic

# Limit results
python main.py search "5-star hotels with beach access" --results 5
```

#### Stats

```bash
python main.py stats
```

### Search Examples

```bash
# Location
python main.py search "hotels near Juhu Beach"
python main.py search "hotels in Goa near beaches"

# Amenities
python main.py search "luxury hotels with spa in Goa"
python main.py search "hotels with pool and gym in Mumbai"

# Attractions
python main.py search "hotels near museums in Delhi"
python main.py search "hotels near shopping malls in Bangalore"

# Category intent
python main.py search "business hotels in Bangalore"
python main.py search "5-star hotels with beach access"
```

---

## Configuration

Key `.env` settings:

```env
# API
GOOGLE_PLACES_API_KEY=your_key_here

# Scraping
MAX_REVIEWS_PER_HOTEL=5
REQUEST_DELAY_SECONDS=2
MAX_RETRIES=3

# Database paths
SQLITE_DB_PATH=data/marriott_hotels.db
CHROMA_DB_PATH=data/chroma_embeddings

# Search
ATTRACTION_RADIUS_KM=5
DEFAULT_SEARCH_RESULTS=10

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/marriott_scraper.log
```

---

## Database

### SQLite Tables

- `hotels`: base hotel info (name, location, ratings, etc.)
- `amenities`: master amenities dictionary
- `hotel_amenities`: many-to-many hotel ↔ amenity
- `hotel_images`: image URLs
- `reviews`: reviews (default 5/hotel)
- `local_attractions`: nearby attractions
- `hotel_attractions`: hotel ↔ attraction with distance

### ChromaDB

- Collection: `marriott_hotels_embeddings`
- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- Dimension: **384**
- Metadata: `name`, `city`, `state`, `amenities`, `nearby_attractions`, `categories`, etc.

---

## Troubleshooting

### 1) Google Places API quota exceeded
- Wait for reset or upgrade billing
- Check usage in Google Cloud Console

### 2) ChromaDB collection not found
- Run embeddings step:
  ```bash
  python main.py embed
  ```
- Ensure SQLite has hotels first (`discover` → `process`)

### 3) No search results
- Check stats:
  ```bash
  python main.py stats
  ```
- Verify `data/marriott_hotels.db` exists and contains records
- Try `--method semantic`

### 4) Slow scraping
- Expected due to rate limiting (`REQUEST_DELAY_SECONDS`)
- Do not reduce delays aggressively (risk blocking)

### 5) Import errors
- Ensure venv is activated
- Reinstall:
  ```bash
  pip install -r requirements.txt
  ```

---

## Performance Notes

- **Batch processing** reduces overhead
- **Rate limiting** prevents throttling/bans
- **Caching** avoids unnecessary re-scraping (raw files persisted)
- **SQLite indexes** improve keyword queries
- **ChromaDB vector search** enables fast similarity retrieval

Expected (approx.) after full run:
- **Hotels**: 80–150
- **Cities**: 40–60
- **Attractions/hotel**: 20–50 within 5km
- **Reviews/hotel**: 5
- **Embeddings**: equals number of hotels

---

## Development

### Add a new city

Edit `config/indian_cities.py`:

```python
INDIAN_CITIES.append({"city": "NewCity", "state": "StateName"})
```

### Tune hybrid weights

In `search/hybrid_search.py`:

```python
results = self.hybrid_search.search(
    query,
    semantic_weight=0.8,
    keyword_weight=0.2,
)
```

### Add amenity categories

Update categorization logic in `processors/data_normalizer.py` (method like `_categorize_amenity()`).

---

## License

Educational use only. You are responsible for compliance with:

- Google Places API Terms of Service
- Marriott.com Terms of Use
- `robots.txt` and scraping policies

---

## Acknowledgments

- **Google Places API** — discovery + attraction data
- **Sentence Transformers** — embeddings
- **ChromaDB** — vector database
- **SQLite** — relational storage

---