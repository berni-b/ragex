from pathlib import Path
from db import get_connection, init_schema
from chunk import load_and_chunk_directory
from embed import embed_texts

DATA_DIR = Path(__file__).parent.parent / "data"
BATCH_SIZE = 100


def index_documents():
    init_schema()
    print("Schema initialized.")

    print(f"\nLoading documents from {DATA_DIR}...")
    files = list(DATA_DIR.glob("*.txt"))
    print(f"Found {len(files)} files:")
    for f in files:
        print(f"  - {f.name} ({f.stat().st_size / 1024:.1f} KB)")

    chunks = load_and_chunk_directory(DATA_DIR)
    print(f"\nCreated {len(chunks)} chunks total")

    # Show chunk distribution per source
    sources = {}
    for c in chunks:
        sources[c["source"]] = sources.get(c["source"], 0) + 1
    for source, count in sources.items():
        print(f"  - {source}: {count} chunks")

    conn = get_connection()
    cur = conn.cursor()

    # Clear existing data
    cur.execute("TRUNCATE chunks")
    print("\nCleared existing data.")

    # Process in batches
    total_batches = (len(chunks) + BATCH_SIZE - 1) // BATCH_SIZE
    print(f"\nEmbedding and inserting {len(chunks)} chunks in {total_batches} batches...")

    for i in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[i:i + BATCH_SIZE]
        texts = [c["content"] for c in batch]
        batch_num = i // BATCH_SIZE + 1

        print(f"  Batch {batch_num}/{total_batches}: embedding {len(batch)} chunks...", end=" ", flush=True)
        embeddings = embed_texts(texts)

        for chunk, embedding in zip(batch, embeddings):
            cur.execute(
                "INSERT INTO chunks (source, content, embedding) VALUES (%s, %s, %s)",
                (chunk["source"], chunk["content"], embedding)
            )

        conn.commit()
        print("done")

    cur.close()
    conn.close()
    print("\nIndexing complete.")


if __name__ == "__main__":
    index_documents()
