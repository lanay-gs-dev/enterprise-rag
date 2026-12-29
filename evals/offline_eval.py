"""Measured baseline; does not fabricate semantic correctness or LLM judge scores."""
import csv, json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from enterprise_rag.pipeline import build_sample_index, answer_question

# Build the index once so every golden question uses the same set of documents.
runtime = build_sample_index(ROOT / 'data/sample')
results = []
with (ROOT / 'evals/golden_questions.csv').open() as f:
    for row in csv.DictReader(f):
        answer, evidence = answer_question(row['question'], runtime, k=3, allowed_levels=('public', 'internal', 'confidential'))
        refuse = row['should_refuse'].lower() == 'true'
        # Check that every cited ID was retrieved. This does not prove that the
        # sentence answers the question correctly.
        citation_valid = all((c in {e.chunk_id for e in evidence} for c in answer.citations))
        # Refusal cases need no supporting source or phrase. For answerable cases
        # check both retrieval and answer text.
        hit = refuse or any((e.source_id == row['expected_source_id'] for e in evidence))
        answer_contains = refuse or row['expected_text_contains'].lower() in answer.text.lower()
        results.append({'question': row['question'], 'expected_refusal': refuse, 'actual_refusal': answer.refused, 'retrieval_hit': hit, 'citation_ids_valid': citation_valid, 'expected_text_in_answer': answer_contains, 'passed': hit and citation_valid and answer_contains and (answer.refused == refuse), 'answer': answer.text})

# Write per-question diagnostics for review and fail the run if any expected outcome
# was missed.
report = {'backend': 'BM25-style lexical / extractive', 'cases': len(results), 'passed': sum((r['passed'] for r in results)), 'citation_id_valid_cases': sum((r['citation_ids_valid'] for r in results)), 'results': results}
(ROOT / 'evals/offline_results.json').write_text(json.dumps(report, indent=2) + '\n')
print(json.dumps({k: v for k, v in report.items() if k != 'results'}))
if report['passed'] != report['cases']:
    sys.exit(1)
