# Reading the evaluation data

[golden_questions.csv](golden_questions.csv) contains one test case per row. The question is the input. For an answerable case, expected_source_id identifies the source and expected_text_contains gives a phrase to check. A true should_refuse means the application should decline to answer.

Run `python3 evals/offline_eval.py` from the project root to regenerate [offline_results.json](offline_results.json). The script overwrites the report. Inspect a failed case in this order:

1. Compare actual_refusal with expected_refusal.
2. For an answerable question, check retrieval_hit for the expected source and expected_text_in_answer for the expected phrase. Refusal cases bypass these two checks.
3. Check citation_ids_valid. It tests whether cited IDs occurred in the retrieved evidence. An empty citation list passes this check too, so it cannot establish factual accuracy.

The separate eval_runner.py checks the expected phrase in retrieved passages and uses different retrieval settings. Its totals need not match this report.
