# Module 3a: Requirement Verification Questions

## Question 1: CSV Reading Approach
The expense claims are in `data/expense_claims.csv`. How should the tool read this file?

**Options:**
- A. Read the CSV file on every tool call (simplest, fine for small files)
- B. Load the CSV once at server startup and cache it in memory
- C. Use a database connection
- **D. Read the CSV on every call (Recommended)** - Keeps the tool stateless and matches the small data size (6 rows). No caching complexity needed for this learning module.

[Answer]:D

---

## Question 2: Error Handling for Missing Asker
When `getattr(ctx.request_context.meta, "asker_id", None)` returns `None`, what error should the tool raise?

**Options:**
- **A. ValueError with message "No asker_id in request metadata" (Recommended)** - Standard Python exception for invalid input, clear message for debugging
- B. RuntimeError with a generic message
- C. Return an empty list silently
- D. Other (please describe)

[Answer]:A

---

## Question 3: Date Format in CSV
The test expects dates in YYYY-MM-DD format (like `2026-12-07`). Should the tool validate or transform dates from the CSV?

**Options:**
- **A. Pass dates through as-is from the CSV (Recommended)** - The CSV already has YYYY-MM-DD format, so no transformation needed. If the CSV format changes, the tool will fail fast.
- B. Parse and reformat every date to ensure YYYY-MM-DD
- C. Add date validation with error messages
- D. Other (please describe)

[Answer]:A

---

## Question 4: Empty Results
When an employee has no claims (or the employee_id doesn't exist), what should the tool return?

**Options:**
- **A. An empty list `[]` (Recommended)** - Matches the test expectation for unknown employees (`test_an_unknown_employee_gets_no_claims`). Clean, simple.
- B. Return a JSON object with a message field explaining "no claims found"
- C. Raise an error
- D. Other (please describe)

[Answer]:A

---

## Question 5: Sorting Claims
Claims should be "newest first". Which field determines "newest"?

**Options:**
- A. `expense_date` - when the expense occurred
- **B. `submitted_on` - when the claim was filed (Recommended)** - This is what employees care about: their most recent submissions. The test data for E012 has EXP-0027 with expense_date 2026-11-20 but submitted_on 2026-11-21, and EXP-0031 with expense_date 2026-12-02 and submitted_on 2026-12-02. The test expects [EXP-0031, EXP-0027], proving it sorts by submitted_on.
- C. Other (please describe)

[Answer]:A

---

## Question 6: Logging Level and Format
The tool should log to stderr only. What should it log?

**Options:**
- **A. Log INFO level: who called the tool and how many claims returned (Recommended)** - Matches the pattern in `search_handbook`. Useful for debugging without being verbose.
- B. Log DEBUG level with full claim details
- C. Log only on errors
- D. No logging at all
- E. Other (please describe)

[Answer]:E -> Log everything

---

## Assumptions

I'm making these assumptions based on the given files and tests:

1. **The CSV structure is fixed**: The columns `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, `submitted_on` are always present in that order.

2. **Data integrity**: The CSV data is valid (no malformed dates, no missing required fields). This is a learning module with synthetic data, not production code.

3. **No concurrent modifications**: The CSV file won't change while the server is running. We read it fresh each time but don't watch for file changes.

4. **Standard library CSV reader**: Python's built-in `csv` module is sufficient; no need for pandas or other heavy libraries.

5. **All amounts are in rupees**: The tool description will state this, but the tool won't convert or validate currency.

6. **Case-sensitive employee_id matching**: Employee IDs like "E017" and "e017" are different. The CSV uses uppercase format.

7. **Return all claim fields**: The tool returns every column from the CSV for each matching claim, as a dictionary per row.

---

Please fill in your `[Answer]:` for each question, then I'll write the requirements document.
