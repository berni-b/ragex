from pathlib import Path

CHUNK_SIZE = 500  # characters
CHUNK_OVERLAP = 50


def chunk_text(text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        if chunk.strip():
            chunks.append(chunk.strip())
        start = end - overlap
    return chunks


def load_and_chunk_file(filepath: Path) -> list[dict]:
    text = filepath.read_text(encoding="utf-8")
    chunks = chunk_text(text)
    return [{"source": filepath.name, "content": c} for c in chunks]


def load_and_chunk_directory(dirpath: Path, glob: str = "*.txt") -> list[dict]:
    all_chunks = []
    for filepath in dirpath.glob(glob):
        all_chunks.extend(load_and_chunk_file(filepath))
    return all_chunks
