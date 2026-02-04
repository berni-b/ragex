# ragex

A simple RAG (Retrieval-Augmented Generation) pipeline using PostgreSQL with pgvector for vector storage and Claude for answer generation.

## Architecture

```
┌─────────────┐     ┌─────────┐     ┌─────────┐     ┌────────────────┐
│  Documents  │ ──▶ │  Chunk  │ ──▶ │  Embed  │ ──▶ │  PostgreSQL    │
│  (.txt)     │     │         │     │         │     │  + pgvector    │
└─────────────┘     └─────────┘     └─────────┘     └────────────────┘
                                                            │
                                                            ▼
┌─────────────┐     ┌─────────┐     ┌─────────┐     ┌────────────────┐
│   Answer    │ ◀── │  Claude │ ◀── │ Context │ ◀── │ Vector Search  │
│             │     │   LLM   │     │         │     │ (similarity)   │
└─────────────┘     └─────────┘     └─────────┘     └────────────────┘
                          ▲
                          │
                    ┌─────────┐     ┌─────────┐
                    │  Query  │ ◀── │  User   │
                    │  Embed  │     │         │
                    └─────────┘     └─────────┘
```

## Components

| Component | Technology | Description |
|-----------|------------|-------------|
| Vector Database | PostgreSQL + pgvector | Stores document chunks with vector embeddings |
| Embeddings | sentence-transformers (all-MiniLM-L6-v2) | Local embedding model, 384 dimensions |
| LLM | Claude (Anthropic API) | Generates answers from retrieved context |
| Container | Docker | Runs PostgreSQL with pgvector extension |

## Project Structure

```
ragex/
├── docker-compose.yml    # PostgreSQL + pgvector container
├── requirements.txt      # Python dependencies
├── README.md
├── scripts/
│   └── download_data.sh  # Downloads sample data from Project Gutenberg
├── data/                 # Document storage (gitignored)
└── src/
    ├── db.py             # Database connection and schema
    ├── embed.py          # Embedding model wrapper
    ├── chunk.py          # Text chunking logic
    ├── index.py          # Document indexing pipeline
    └── query.py          # RAG query pipeline
```

## Setup

### Prerequisites

- Python 3.10+
- Docker and Docker Compose

### Installation

1. **Clone and set up virtual environment:**
   ```bash
   cd ragex
   python -m venv .venv
   source .venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start PostgreSQL:**
   ```bash
   docker compose up -d
   ```

4. **Download sample data:**
   ```bash
   ./scripts/download_data.sh
   ```
   This downloads "Der Zauberberg" (Thomas Mann) from Project Gutenberg.

5. **Set your Anthropic API key:**
   ```bash
   export ANTHROPIC_API_KEY=sk-ant-...your-key...
   ```

## Usage

### Indexing Documents

Run the indexing script (or place your own `.txt` files in `data/` first):

```bash
cd src
python index.py
```

This will:
1. Initialize the database schema
2. Load and chunk all `.txt` files
3. Generate embeddings for each chunk
4. Store chunks and embeddings in PostgreSQL

### Querying

**With command-line argument:**
```bash
python query.py "Your question here"
```

**Interactive mode:**
```bash
python query.py
# Enter your question when prompted
```

## How It Works

### 1. Chunking (`chunk.py`)

Documents are split into overlapping chunks to:
- Fit within embedding model context limits
- Preserve context at chunk boundaries

```python
CHUNK_SIZE = 500      # characters per chunk
CHUNK_OVERLAP = 50    # overlap between consecutive chunks
```

### 2. Embedding (`embed.py`)

Uses `all-MiniLM-L6-v2` from sentence-transformers:
- Runs locally (no API calls)
- Produces 384-dimensional vectors
- Supports multilingual text

### 3. Storage (`db.py`)

Chunks are stored in PostgreSQL with the pgvector extension:

```sql
CREATE TABLE chunks (
    id SERIAL PRIMARY KEY,
    source TEXT,              -- source filename
    content TEXT,             -- chunk text
    embedding vector(384)     -- embedding vector
);

-- IVFFlat index for fast approximate nearest neighbor search
CREATE INDEX chunks_embedding_idx
ON chunks USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);
```

### 4. Retrieval (`query.py`)

When you ask a question:
1. The query is embedded using the same model
2. PostgreSQL finds the most similar chunks using cosine distance:
   ```sql
   SELECT source, content
   FROM chunks
   ORDER BY embedding <=> query_embedding
   LIMIT 5;
   ```
3. The `<=>` operator computes cosine distance (1 - cosine similarity)

### 5. Generation (`query.py`)

Retrieved chunks are formatted into a prompt and sent to Claude:

```
Based on the following context, answer the question.
If the answer cannot be found in the context, say so.

Context:
[Source: file1.txt]
...chunk content...

---

[Source: file2.txt]
...chunk content...

Question: <user's question>
```

## Configuration

### Chunking Parameters

Edit `src/chunk.py`:
```python
CHUNK_SIZE = 500      # increase for more context per chunk
CHUNK_OVERLAP = 50    # increase for better continuity
```

### Retrieval Parameters

Edit `src/query.py`:
```python
TOP_K = 5             # number of chunks to retrieve
```

### Embedding Model

Edit `src/embed.py`:
```python
MODEL_NAME = "all-MiniLM-L6-v2"  # or any sentence-transformers model
```

If you change the model, update `EMBEDDING_DIM` in `src/db.py` to match.

### Database Connection

Edit `src/db.py`:
```python
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "ragex",
    "user": "ragex",
    "password": "ragex",
}
```

## Troubleshooting

### Connection refused

PostgreSQL isn't running. Start it:
```bash
docker compose up -d
```

### Docker permission denied

Add yourself to the docker group:
```bash
sudo usermod -aG docker $USER
newgrp docker
```

Or use sudo:
```bash
sudo docker compose up -d
```

### vector type not found

The pgvector extension isn't installed. This should be automatic with the `pgvector/pgvector:pg16` image. Try:
```bash
docker compose down -v
docker compose up -d
```

## Dependencies

- `sentence-transformers` - Local embedding models
- `psycopg2-binary` - PostgreSQL driver
- `pgvector` - pgvector Python bindings
- `anthropic` - Claude API client
