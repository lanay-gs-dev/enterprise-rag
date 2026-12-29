"""Enterprise RAG ingestion, chunking, and embedding package."""

# Re-export common helpers so demo scripts can import them from enterprise_rag.
from enterprise_rag.chunking import ChunkingConfig, chunk_document
from enterprise_rag.embeddings import embed_query, embed_texts
from enterprise_rag.ingestion import load_markdown_documents
from enterprise_rag.models import Answer, Document, DocumentChunk, MetadataValidationError, RetrievedChunk

# List the names included by a wildcard import. Other helpers stay in their
# individual modules.
__all__ = [
    "Answer",
    "ChunkingConfig",
    "Document",
    "DocumentChunk",
    "MetadataValidationError",
    "RetrievedChunk",
    "chunk_document",
    "embed_query",
    "embed_texts",
    "load_markdown_documents",
]
