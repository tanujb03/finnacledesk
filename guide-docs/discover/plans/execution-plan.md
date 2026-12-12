# Module 2 Execution Plan

## Files to Change (in order)

### 1. `build_index.py` — Fill `split_into_rules(text)`
**What:** Parse the cleaned handbook text into 12 rules using the given `RULE_ID_PATTERN` regex.

**How:** 
- Use `RULE_ID_PATTERN.finditer(text)` to find all headings with their positions
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from the end of the current heading to the start of the next heading (or end of file for the last rule)
- Strip whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return a list of dicts with keys: rule_id, title, text, full_content

**Why first:** The index builder needs this function to split the handbook before embedding. Without it, `build_index.py` raises `NotImplementedError`.

### 2. `handbook_search.py` — Fill `search(question)`
**What:** Return the 5 closest handbook passages to the question, best match first, each with a score from 0 to 1.

**How:**
- Call `embed_question(question)` to get the question's embedding vector
- Call `open_collection()` to get the Chroma collection
- Use `collection.query(query_embeddings=[embedding], n_results=TOP_K)` to find the closest passages
- For each result, extract metadata and calculate score = 1 - distance, clamped to [0, 1]
- Build a list of dicts with keys: rule_id, title, text, source (from metadata), score
- Return the list (Chroma already sorts by distance, so best match is first)

**Why second:** The handler calls this function to search the handbook. It depends on the index existing (built in step 1), but it doesn't depend on `found_rule_ids()`.

### 3. `handbook_search.py` — Fill `found_rule_ids(reply, passages)`
**What:** Extract rule IDs from the reply that the search actually found, in the order mentioned, without duplicates.

**How:**
- Use `RULE_ID.findall(reply)` to extract all rule IDs from the reply text
- Build a set of valid IDs from passages: `{p["rule_id"] for p in passages}`
- Iterate through the extracted IDs in order, keeping only those in the valid set
- Use a set to track IDs already seen, so each ID appears at most once
- Return the filtered list

**Why last:** This function is called by the handler after Gemini replies. It's the final filter before showing citations to the user.

## Tests to Run

### During development
- `uv run pytest tests/test_module2.py -v` — Run after each function is complete to verify it works

### Final verification (all five success criteria)
1. `uv run pytest tests/test_module2.py` — All tests pass (live test skipped)
2. `uv run build_index.py` — Ends with "Rules indexed: 12"
3. `uv run ask.py "What is my meal limit?" --as E012` — Cites FIN-001
4. `uv run ask.py "What does rule FIN-099 say?" --as E012` — No citation for FIN-099
5. `uv run check.py` — All checks pass

### No new tests needed
The locked tests in `tests/test_module2.py` cover all the requirements. We won't add extra tests unless we find an edge case the locked tests miss.

## What We Will NOT Do

- **Don't change given code:** The download, embedding, `open_collection()`, `embed_question()`, `handler.py`, `main.py`, `ui/`, and `tests/test_module2.py` stay as they are.
- **Don't change library versions:** Keep `chromadb==1.5.9` and all other pinned versions in `pyproject.toml`.
- **Don't add query expansion or reranking:** We use Chroma's search results directly.
- **Don't add conversation history to search:** The search is stateless (Module 2 scope).
- **Don't add error recovery in search():** Let exceptions bubble up. The handler's try-except catches them.

## Work Estimate

**One unit of work:** Three functions that fit together as one deliverable. All three must work together for the desk to cite real rules correctly.

**Time estimate:** 30–45 minutes (10 min per function, 15 min for testing and fixes).
