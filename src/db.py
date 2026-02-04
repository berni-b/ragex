import psycopg2
from pgvector.psycopg2 import register_vector

DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "ragex",
    "user": "ragex",
    "password": "ragex",
}

EMBEDDING_DIM = 384  # all-MiniLM-L6-v2 dimension


def get_connection(register=True):
    conn = psycopg2.connect(**DB_CONFIG)
    if register:
        register_vector(conn)
    return conn


def init_schema():
    conn = get_connection(register=False)
    cur = conn.cursor()
    cur.execute("CREATE EXTENSION IF NOT EXISTS vector")
    conn.commit()
    register_vector(conn)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS chunks (
            id SERIAL PRIMARY KEY,
            source TEXT,
            content TEXT,
            embedding vector(%s)
        )
    """, (EMBEDDING_DIM,))
    cur.execute("""
        CREATE INDEX IF NOT EXISTS chunks_embedding_idx
        ON chunks USING ivfflat (embedding vector_cosine_ops)
        WITH (lists = 100)
    """)
    conn.commit()
    cur.close()
    conn.close()


if __name__ == "__main__":
    init_schema()
    print("Schema initialized.")
