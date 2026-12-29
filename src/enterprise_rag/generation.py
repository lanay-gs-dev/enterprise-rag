"""Extractive grounded answers. Model output is never required for the baseline."""
import re
from enterprise_rag.models import Answer, RetrievedChunk
from enterprise_rag.lexical import tokens
REFUSAL_TEXT = 'I cannot answer that from the available documents.'
MINIMUM_EVIDENCE_SCORE = 0.25

# This pattern catches a few suspicious phrases. It cannot detect every instruction
# hidden in a document.
INJECTION = re.compile('ignore .{0,40}instructions|system prompt|reveal .{0,30}(secret|password)|disregard .{0,30}(rule|instruction)', re.I)

# No LLM is called here. The answer is assembled from sentences in the returned
# evidence.
def answer_from_evidence(question, retrieved, minimum_score=MINIMUM_EVIDENCE_SCORE):
    if not question.strip():
        raise ValueError('question cannot be blank')
    if INJECTION.search(question):
        return Answer(REFUSAL_TEXT, [], True)
    query = set(tokens(question))
    selected = []
    for chunk in retrieved:
        if chunk.score < minimum_score:
            continue
        for sentence in re.split('(?<=[.!?])\\s+|\\n+', chunk.text):
            sentence = sentence.strip().lstrip('#*- ')
            if not sentence or INJECTION.search(sentence):
                continue
            # Count distinct matching query terms. Require at least half, rounded
            # up, with a minimum of one.
            overlap = len(query & set(tokens(sentence)))
            if overlap >= max(1, math_ceil(len(query) * 0.5)):
                selected.append((overlap, sentence, chunk.chunk_id))
    # Prefer stronger term overlap, skip duplicate sentences and keep up to three
    # with their source IDs.
    selected.sort(key=lambda x: -x[0])
    lines = []
    citations = []
    for _, sentence, cid in selected:
        if sentence in [x[0] for x in lines]:
            continue
        lines.append((sentence, cid))
        if cid not in citations:
            citations.append(cid)
        if len(lines) == 3:
            break
    # Refuse if no sentence qualifies. For threshold questions also require a
    # numeric clue.
    if not lines:
        return Answer(REFUSAL_TEXT, [], True)
    if 'threshold' in question.lower() and (not any((re.search('\\d|\\b(one|two|three|four|five|ten|hundred|thousand)\\b', text, re.I) for text, _ in lines))):
        return Answer(REFUSAL_TEXT, [], True)
    return Answer('\n'.join((f'{text} [{cid}]' for text, cid in lines)), citations, False)

def math_ceil(value):
    return int(value) if value == int(value) else int(value) + 1
