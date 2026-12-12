# Module 2 Test Report

## Test Environment

After encountering ChromaDB/WSL path issues, the project was copied to `C:\Users\Tanuj\FinnacleDesk` for testing. All tests completed successfully from this Windows path.

## Test Results

### 1. Unit Tests: `uv run pytest tests/test_module2.py`

```
============================ test session starts ============================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\Tanuj\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                           collected 7 items                                                            
tests\test_module2.py ......s                                          [100%]
======================= 6 passed, 1 skipped in 9.33s ========================
```

**Status:** ✓ PASS — All 6 tests passed, 1 skipped (the live test requires RUN_LIVE=1)

### 2. Build Index: `uv run build_index.py`

```
============================================================
Building Finance Handbook Index
============================================================
Downloaded handbook: 3916 characters
Saved handbook to: handbook\finance-policy.md
Generating embeddings for 12 passages...
  Embedded 5/12 passages
  Embedded 10/12 passages
Generated 12 embeddings
Building ChromaDB index...
Stored 12 passages in ChromaDB collection 'finance_handbook'
Index saved to: chroma_data/
============================================================
✓ Index building complete!
  - Handbook: handbook\finance-policy.md
  - Index: chroma_data/
  - Rules indexed: 12
============================================================
```

**Status:** ✓ PASS — Ends with "Rules indexed: 12"

### 3. Meal Limit Question: `uv run ask.py "What is my meal limit?" --as E012`

```json
{
  "reply": "Your meal limit depends on your grade, which is set out in HR-017 (FIN-001). The meal limits (the whole bill) per meal for FinWorks staff only during business travel or a working day spent on client work are:\n\n* Grade 1: ₹1,500 (FIN-001)\n* Grade 2: ₹2,000 (FIN-001)\n* Grade 3: ₹2,500 (FIN-001)",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Status:** ✓ PASS — Cites FIN-001 only (which the reply mentions). No other citations shown.

### 4. Fake Rule FIN-099: `uv run ask.py "What does rule FIN-099 say?" --as E012`

```json
{
  "reply": "The handbook passages provided do not contain rule FIN-099. If the handbook doesn't cover your question, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Status:** ✓ PASS — No citation for FIN-099. The reply mentions FIN-099 but it doesn't appear in citations because the search never found it.

### 5. Code Quality: `uv run check.py`

```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Status:** ✓ PASS — Every line passes (8/8 checks)

## Summary

All five success criteria met:
1. ✓ pytest tests pass
2. ✓ Index builds with 12 rules
3. ✓ Meal question cites FIN-001 correctly
4. ✓ Fake rule FIN-099 is not cited
5. ✓ All code quality checks pass

## Implementation Details

### How RAG Works in This Module

**Retrieval-Augmented Generation (RAG)** means the AI doesn't answer from memory alone. Instead:

1. **Split the handbook** (`split_into_rules()`): The 12 rules become 12 separate passages, each embedded as a vector that represents its meaning.

2. **Search by meaning** (`search()`): When you ask "What is my meal limit?", the question becomes a vector. We find the 5 closest passage vectors using cosine similarity (how similar two directions are in high-dimensional space). Score = 1 - distance, so 1.0 means perfect match, 0.0 means unrelated.

3. **Give context to Gemini**: The desk puts the top passages into the prompt before the question, so Gemini answers based on those specific rules.

4. **Filter citations** (`found_rule_ids()`): Gemini might mention rule IDs in its reply. We extract them with regex, but only show ones the search actually found. This stops made-up rules like FIN-099 from appearing as sources.

### Why Cosine Similarity?

Embeddings turn text into vectors (lists of numbers). Two passages about the same topic point in similar directions. Cosine similarity measures the angle between vectors:
- 0° (cosine = 1, distance = 0): Same meaning → score 1.0
- 90° (cosine = 0, distance = 1): Unrelated → score 0.0

We use 1 - distance so higher scores mean better matches, which is easier to understand.

### Why Filter Rule IDs?

Large language models can "hallucinate" plausible-sounding information. If Gemini says "Per FIN-099, you can claim...", but FIN-099 doesn't exist, showing it as a source would mislead the finance team. By checking every ID against the passages list, we guarantee citations are real.
