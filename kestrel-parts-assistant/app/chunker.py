"""Splits catalogue documents into chunks for retrieval."""
from pathlib import Path

CHUNK_SIZE = 400  # characters


def load_chunks(catalogue_dir: str) -> list[dict]:
    chunks = []
    for path in sorted(Path(catalogue_dir).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for i in range(0, len(text), CHUNK_SIZE):
            chunks.append({"doc": path.name, "chunk_id": f"{path.name}#{i // CHUNK_SIZE}", "text": text[i:i + CHUNK_SIZE]})
    return chunks
