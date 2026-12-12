# Module 2: Requirement Verification Questions

These questions clarify how the three functions should behave. Answer each by filling in the `[Answer]:` line.

---

## Q1: Rule text boundaries

When splitting the handbook, where does one rule's text end?

A. At the start of the next rule's heading (the line starting with `###`)  
B. At the end of the paragraph, leaving a blank line before the next heading  
C. Including the next rule's heading line  
D. Other (please describe)

**Recommended: A** — The task says "A rule's text runs from the end of its heading to the start of the next heading, so no rule swallows the next one."

[Answer]:A

---

## Q2: Score calculation

The score measures how close a passage is to the question. How is it calculated?

A. 1 minus the cosine distance (so 0 = opposite direction, 1 = same direction)  
B. The cosine distance itself (0 = same, 1 = opposite)  
C. The raw similarity score from Chroma, without transformation  
D. Other (please describe)

**Recommended: A** — The task says "The score is 1 minus the cosine distance that Chroma returns, kept between 0 and 1."

[Answer]:A

---

## Q3: Rule ID extraction from reply

When finding which rule IDs the reply mentions, should we match them case-sensitively?

A. Yes, only uppercase letters (FIN-001, not fin-001)  
B. No, accept any case  
C. Accept any case but normalize to uppercase in the result  
D. Other (please describe)

**Recommended: A** — The handbook uses uppercase rule IDs (FIN-001, AUTO-001), and the given `RULE_ID` regex in `handbook_search.py` matches `[A-Z]+-\d{3}`, which is uppercase only.

[Answer]:A

---

## Q4: Order of rule IDs in found_rule_ids()

When the reply mentions multiple rule IDs, in what order should they be returned?

A. In the order the search ranked them (best match first)  
B. In the order the reply first mentions them (reading left to right)  
C. Alphabetically by rule ID  
D. Other (please describe)

**Recommended: B** — The docstring says "in the order the reply first names them", and the test shows the reply mentions FIN-001 twice, but it should appear only once in the result.

[Answer]:B

---

## Q5: Duplicate rule IDs in reply

If the reply mentions FIN-001 multiple times, should it appear multiple times in the result?

A. No, each rule ID appears at most once  
B. Yes, once for each mention  
C. Only if it's mentioned in different sentences  
D. Other (please describe)

**Recommended: A** — The function returns a list of unique IDs. Showing FIN-001 as a source twice would be redundant.

[Answer]:A

---

## Q6: Handling edge cases in search

If the handbook index doesn't exist or the search fails, what should `search()` do?

A. Raise an exception and let the caller handle it  
B. Return an empty list  
C. Log a warning and return an empty list  
D. Other (please describe)

**Recommended: A** — The given `open_collection()` already raises `FileNotFoundError` if the index is missing. The handler in `handler.py` has a try-except that catches search failures and continues without handbook context.

[Answer]:D - Return an empty list only when the search finds nothing. If the index hasn't been built, the given open_collection() raises a clear error asking to run build_index.py, and search() doesn't catch that error, so I see it."

---

## Assumptions

Based on the given code and tests, I'm making these assumptions:

1. **Handbook structure is stable**: Each rule has exactly one heading that matches `RULE_ID_PATTERN` (### **FIN-001 Title**), and no other text matches this pattern.

2. **Chroma returns distances, not similarities**: The collection uses `{"hnsw:space": "cosine"}`, which means Chroma's `.query()` returns cosine distances (0 = identical, 1 = orthogonal), so we calculate score = 1 - distance.

3. **TOP_K is sufficient**: Returning 5 passages (the value of `TOP_K`) gives Gemini enough context without overwhelming the prompt.

4. **Rule IDs are unique**: No two rules share the same ID, so we can use rule IDs as Chroma document IDs.

5. **Text encoding**: The handbook is UTF-8, and all text processing (splitting, regex matching) works with Python strings without special encoding handling.

6. **No partial matches**: A rule ID must match the full pattern (e.g., "FIN-001"), not substrings like "FIN-0" or "001".
