from dataclasses import dataclass
from pathlib import Path
import tempfile
from enterprise_rag.chunking import chunk_document
from enterprise_rag.generation import answer_from_evidence
from enterprise_rag.ingestion import load_markdown_documents
from enterprise_rag.models import DocumentChunk
from enterprise_rag.lexical import search

@dataclass(frozen=True)
class RagRuntime:
    persist_dir: str
    chunk_count: int
    chunks: tuple[DocumentChunk, ...] = ()
    backend: str = 'lexical'

# Start here to prepare the knowledge base. Both paths use the same validated
# documents and chunks.
def build_sample_index(docs_path, backend='lexical'):
    documents = load_markdown_documents(docs_path)
    chunks = [c for d in documents for c in chunk_document(d)]
    # The default path keeps text in memory. Only the vector path loads embedding
    # and Chroma dependencies.
    if backend == 'lexical':
        return RagRuntime('', len(chunks), tuple(chunks))
    if backend != 'vector':
        raise ValueError('Unknown backend')
    from enterprise_rag.embeddings import embed_texts
    from enterprise_rag.vectorstore import build_index
    directory = tempfile.mkdtemp(prefix='enterprise-rag-demo-')
    # Keep the texts and vectors in matching order so each vector points back to its
    # source passage.
    count = build_index(chunks, embed_texts([c.text for c in chunks]), persist_dir=directory)
    return RagRuntime(directory, count, tuple(chunks), 'vector')

def answer_question(question, runtime, k=3, allowed_levels=('public', 'internal')):
    """Local lexical baseline filters source labels before ranking. Not authentication."""
    # Lexical search filters before ranking. The vector branch filters after the top
    # k are returned, so it may return fewer results. Use an authorized corpus when
    # building the vector index.
    if runtime.backend == 'lexical':
        retrieved = search(question, runtime.chunks, k, allowed_levels)
    else:
        from enterprise_rag.retrieval import retrieve
        retrieved = [c for c in retrieve(question, k=k, persist_dir=runtime.persist_dir) if c.metadata.get('security_level') in allowed_levels]
    # Return the answer alongside the evidence so a reviewer can inspect both.
    return (answer_from_evidence(question, retrieved), retrieved)
