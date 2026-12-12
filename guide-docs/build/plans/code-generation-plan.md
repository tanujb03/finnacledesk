# Module 2 Code Generation Plan

This plan breaks the implementation into small, verifiable steps. Each step has a checkbox that will be ticked when complete.

---

## Function 1: `split_into_rules(text)` in `build_index.py`

### Step 1: Find all rule headings with the regex
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all matches (headings like `### **FIN-001 Meals**`)
- [x] Convert the iterator to a list so we can access matches by index
- [x] **Why:** We need to know where each heading starts and where the next one starts, so we can extract the text between them

### Step 2: Extract rule data for each match
- [x] Loop through matches with `enumerate()` to track position
- [x] For each match, extract `rule_id = match.group(1)` and `title = match.group(2)`
- [x] Find the text start position: `match.end()` (right after the heading)
- [x] Find the text end position: start of next heading, or `len(text)` for the last rule
- [x] **Why:** Each rule's text runs from the end of its heading to the start of the next heading (or end of file)

### Step 3: Build the rule dict
- [x] Extract `text = text[start:end].strip()` to get the rule's content without leading/trailing whitespace
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"` (the format that gets embedded)
- [x] Create a dict with keys: `rule_id`, `title`, `text`, `full_content`
- [x] Append to a results list
- [x] **Why:** This is the format `embed_passages()` and Chroma expect

### Step 4: Return the list of rules
- [x] Return the list (should have 12 rules for the Finance handbook)
- [x] **Why:** `build_index()` will embed and store these passages

---

## Function 2: `search(question)` in `handbook_search.py`

### Step 5: Embed the question and open the collection
- [x] Call `embedding = embed_question(question)` to get the question as a vector
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] **Why:** We need the question's embedding to find similar passages, and the collection to query

### Step 6: Query Chroma for closest passages
- [x] Call `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] **Why:** Chroma returns the TOP_K (5) closest passages by cosine distance

### Step 7: Extract results and calculate scores
- [x] Loop through results using indices (Chroma returns parallel lists: `ids`, `metadatas`, `distances`)
- [x] For each result at index `i`: get `rule_id = results['ids'][0][i]`, `metadata = results['metadatas'][0][i]`, `distance = results['distances'][0][i]`
- [x] Calculate `score = 1.0 - distance`, then clamp it: `score = max(0.0, min(1.0, score))`
- [x] **Why:** Chroma's cosine distance is 0 (identical) to 2 (opposite). Score = 1 - distance gives us 1 (perfect match) to 0 (no match), and clamping handles any numerical edge cases

### Step 8: Build passage dicts and return
- [x] For each result, create a dict with keys: `rule_id` (from metadata), `title` (from metadata), `text` (from metadata), `source` (from metadata), `score` (calculated above)
- [x] Append to a results list
- [x] Return the list (already sorted best-first by Chroma)
- [x] **Why:** This is the format the handler expects for building citations

---

## Function 3: `found_rule_ids(reply, passages)` in `handbook_search.py`

### Step 9: Extract all rule IDs from the reply
- [x] Use `RULE_ID.findall(reply)` to find all matches of the pattern `[A-Z]+-\d{3}` in the reply text
- [x] **Why:** Gemini might mention multiple rule IDs, and we need to check each one

### Step 10: Build a set of valid rule IDs from passages
- [x] Create `valid_ids = {p["rule_id"] for p in passages}`
- [x] **Why:** Set lookup is O(1), so checking if an ID is valid is fast

### Step 11: Filter and deduplicate
- [x] Create an empty list `result = []` and an empty set `seen = set()`
- [x] Loop through extracted IDs in order
- [x] For each ID: if it's in `valid_ids` and not in `seen`, append it to `result` and add it to `seen`
- [x] **Why:** We keep only IDs the search found, in the order the reply mentions them, with each ID appearing at most once

### Step 12: Return the filtered list
- [x] Return `result`
- [x] **Why:** The handler uses this list to build the citations shown to the user

---

## Verification

After implementing all steps:
- [x] Run `uv run pytest tests/test_module2.py` to verify all functions work correctly
- [x] Run `uv run build_index.py` to verify the handbook splits into 12 rules and indexes successfully
- [x] Run `uv run check.py` to verify code quality (no linting or type errors)
