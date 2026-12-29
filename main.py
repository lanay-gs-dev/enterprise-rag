"""Convenience entry point for the current Enterprise RAG build."""

from scripts.ingest_demo import main


# Running python main.py previews document ingestion and chunk counts. For a
# question and answer, run scripts/run_rag_demo.py instead.
if __name__ == "__main__":
    main()
