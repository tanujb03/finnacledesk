# Module 2 Requirements: RAG over the Finance Handbook

## Goal

Add retrieval-augmented generation (RAG) to FinnacleDesk so it answers Finance questions using the company's handbook instead of Gemini's training data. The desk must cite only the rules the search actually found, never showing made-up rule IDs like FIN-099 as sources.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules(text)` splits the cleaned handbook text into 12 separate rules, each with its rule_id (e.g., "FIN-001"), title (e.g., "Meals"), text (the rule's content from after the heading to the next heading), and full_content (formatted as "FIN-001 Meals\n\n{text}" for embedding).

**Why:** Each rule becomes one passage in the vector index. Splitting at heading boundaries ensures no rule swallows the next one's content.

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks we get exactly 12 rules with unique IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" but not "FIN-003".

### FR2: Search by meaning, not keywords
**What:** `search(question)` embeds the question (using the given `embed_question()`), queries the Chroma collection (using the given `open_collection()`), and returns the TOP_K (5) closest passages, best match first. Each passage has rule_id, title, text, source, and score (1 minus cosine distance, clamped to 0–1).

**Why:** Embedding-based search finds rules by meaning, so "What can I claim for a taxi?" matches FIN-006 (Local conveyance) even though the word "taxi" appears in the question but "auto, metro" appears in the rule.

**Test:** `test_the_closest_rule_comes_first()` and `test_passages_are_best_first_with_all_their_fields()` check that the fake index returns FIN-003 first with score > 0.99, and that all passages have the required fields in descending score order.

### FR3: Filter out made-up rule IDs
**What:** `found_rule_ids(reply, passages)` extracts all rule IDs from the reply text (matching the pattern `[A-Z]+-\d{3}`), keeps only those that appear in the search's passages, removes duplicates, and returns them in the order the reply first mentions them.

**Why:** Gemini sometimes invents plausible-sounding rule IDs. The finance team must trust that every cited source is real, so we show only IDs the search found.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` gives a reply mentioning FIN-099 and FIN-001 twice, with passages for FIN-001 and FIN-003, and checks the result is `["FIN-001"]`. `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full flow in `handler.py`.

### FR4: Integration with handler
**What:** The existing `handler.py` already calls `search()`, builds a prompt with the passages, calls Gemini, and uses `found_rule_ids()` to build the citations list. No changes to the handler are needed.

**Why:** The handler is given and working. Our three functions fit into the existing flow.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` runs the full flow through the handler with a fake search and Gemini, checking that FIN-099 doesn't appear in citations.

## Guardrails

### G1: Keys stay in .env
**What must never happen:** The Gemini API key must never be printed, logged, or written to any file outside `.env`.

**How code enforces it:** Our functions don't touch the key. The given `embed_question()` and `embed_passages()` read it from the environment with `os.getenv("GEMINI_API_KEY")`.

**Test:** At Finish, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. No output means no leaked keys.

### G2: Don't change given code
**What must never happen:** The given helpers (`open_collection()`, `embed_question()`, the download, the embedding, `handler.py`, `main.py`, `ui/`, and the locked tests) must not be modified.

**How code enforces it:** We write only the bodies of three functions marked "Module 2: yours to fill."

**Test:** Visual inspection of the diff before commit. Only `build_index.py` (the `split_into_rules()` body) and `handbook_search.py` (`search()` and `found_rule_ids()` bodies) change, plus any extra test file we add.

### G3: Scores between 0 and 1
**What must never happen:** A passage's score must never be negative or above 1, even if Chroma returns an unexpected distance.

**How code enforces it:** After calculating `score = 1 - distance`, we clamp it: `max(0.0, min(1.0, score))`.

**Test:** `test_passages_are_best_first_with_all_their_fields()` checks `assert all(0.0 <= s <= 1.0 for s in scores)`.

### G4: Never show a fake rule ID
**What must never happen:** A rule ID that the search didn't find must never appear in the citations list, even if Gemini mentions it in the reply.

**How code enforces it:** `found_rule_ids()` checks each extracted ID against the passages list. If `rule_id not in [p["rule_id"] for p in passages]`, it's excluded.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` and `test_a_made_up_rule_is_never_shown_as_a_source()` both verify that FIN-099 (not in passages) is filtered out.

## Out of Scope

- **Multi-turn conversation:** The search is stateless; it doesn't remember earlier messages in the conversation. (History is passed to the handler but not used in Module 2.)
- **Fallback when no match:** If the search finds nothing relevant, we pass whatever passages Chroma returns. Gemini decides whether to say "not covered."
- **Query expansion or reranking:** We embed the question once and return Chroma's top results as-is.
- **Testing with real Gemini:** The locked tests use fakes. The live test (marked `@pytest.mark.live`) runs only when `RUN_LIVE=1`.

## Success Criteria

The module is done when all five checks pass:

1. **Unit tests pass:** `uv run pytest tests/test_module2.py` shows all tests passed (the live test is skipped).
2. **Index builds correctly:** `uv run build_index.py` ends with "Rules indexed: 12".
3. **Meal question works:** `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, and its citations list only FIN-001 or other rules the reply names.
4. **Fake rule rejected:** `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099 (since it doesn't exist in the handbook).
5. **Code quality:** `uv run check.py` passes every line (no linting, type or formatting errors).
