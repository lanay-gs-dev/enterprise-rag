# Enterprise RAG

Ask a question about a synthetic company policy. The application returns supporting sentences with citations or declines to answer when evidence is insufficient.

## Local demo

    python3 scripts/offline_demo.py 'Is MFA required?'
    python3 evals/offline_eval.py
    python3 -m unittest discover -s tests -p test_offline.py

The demo uses Python 3.10+ and synthetic records. The CLI permits all sample labels for evaluation. Security labels alone do not authenticate users.

## RAG architecture


```mermaid
flowchart TD
    A[Synthetic Markdown and metadata] --> B[Validate and chunk]
    B --> C[Filter permitted source labels]
    C --> D[BM25-style lexical retrieval]
    D --> E[Evidence sufficiency checks]
    E --> F[Extractive answer with chunk citations]
    E --> G[Unsupported-question refusal]
    F --> H[CLI or FastAPI]
    G --> H
```

The default answer path quotes source sentences. It is an explainable retrieval baseline, not free-form LLM generation.

## Optional integrations

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install '.[api,ui,vector]'
uvicorn api:app --host 127.0.0.1 --port 8000
streamlit run app.py
```

FastAPI provides `/health` and `/ask`. The response includes answer text, citation IDs, refusal status and retrieved evidence. The API currently uses the lexical runtime. To experiment with the vector implementation, call `build_sample_index(path, backend='vector')`; this downloads a sentence-transformer model and uses Chroma. Optional integrations could not be installed locally; their integration suite subsequently passed on GitHub Actions. Requirements are bounded, but a resolved lock and vulnerability scan remain pending.

## Evaluation and engineering decisions

The recorded development evaluation passes **25 of 25** existing golden questions. Citation IDs are valid in all cases; this is not a claim of 100% factual correctness. A required-control paraphrase regression is now covered; this small development set does not prove general answer quality. See [recorded results](evals/offline_results.json) and [evaluation notes](docs/evaluation.md).

- Separate metadata, retrieval, generation and presentation so failures can be inspected.
- Prefer a reproducible offline baseline before adding model and infrastructure dependencies.
- Keep ownership, evidence and human review visible in AI-assisted business workflows.
- Treat instructions in source documents and model responses as untrusted.
- Make production gaps explicit: no enterprise identity, production authorization or complete injection defense.

## AWS and consulting context

[Deployment notes](docs/deployment.md) and [AWS access map](docs/aws-access-control-map.md) preserve prior architecture work. Current cloud availability has not been verified.
