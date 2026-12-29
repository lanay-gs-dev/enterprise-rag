from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from enterprise_rag import ChunkingConfig, chunk_document, load_markdown_documents


def main() -> None:
    # Read the sample Markdown files and validate their metadata before splitting.
    documents = load_markdown_documents(ROOT / "data" / "sample")
    chunk_count = 0

    for document in documents:
        # Use smaller chunks than the regular pipeline to make boundaries visible
        # in this demo. The overlap preserves context between neighboring chunks.
        chunks = chunk_document(document, ChunkingConfig(max_chars=320, overlap_chars=60))
        chunk_count += len(chunks)
        print(f"{document.source_id}: {len(chunks)} chunks from {document.title}")
        # Print IDs and character counts so the split can be checked without
        # printing the source text.
        for chunk in chunks:
            print(f"  - {chunk.chunk_id}: {len(chunk.text)} chars")

    print(f"\nLoaded {len(documents)} documents and created {chunk_count} chunks.")


if __name__ == "__main__":
    main()
