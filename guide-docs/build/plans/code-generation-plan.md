# Module 3a: Code Generation Plan

This plan adds the `get_my_expense_claims` tool to `finnacle_mcp_server/server.py`.

## Step 1: Add the Empty Input Model
- [x] Create class `GetMyExpenseClaimsInput(BaseModel)` with no fields
- [x] Add docstring: "The checked input of get_my_expense_claims. No fields: the tool takes no arguments."
- [x] Place it after the `SearchHandbookInput` class (around line 29)

**Why:** Pydantic validates the tool's input schema. An empty model means the tool accepts no arguments, so the AI model has no way to specify whose claims to retrieve. This enforces the security requirement.

## Step 2: Create the Tool Function Signature
- [x] Define `def get_my_expense_claims(ctx: Context) -> str:`
- [x] Add the `@mcp.tool()` decorator above it
- [x] Place it after the existing `search_handbook` tool (after line 48)

**Why:** The `@mcp.tool()` decorator registers this function as an MCP tool. The function takes only `Context` (no other parameters), which gives us access to request metadata but prevents the model from passing arguments.

## Step 3: Write the Tool's Docstring for the AI Model
- [x] Write a docstring that describes:
  - What the tool does: "Get the expense claims of the employee who is asking."
  - That it takes no input
  - What it returns: "a JSON list of claims, newest first (by expense_date)"
  - Each field and its format: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (integer, rupees), status, decided_by, submitted_on (YYYY-MM-DD)

**Why:** The AI model reads this description to understand when and how to use the tool. It needs to know the output format to parse the results correctly.

## Step 4: Read and Validate the Asker ID
- [x] Call `asker_id = asker_id_from(ctx)` to get who is asking
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker_id in request metadata")`
- [x] Log at DEBUG level: `logger.debug("get_my_expense_claims called by %s", asker_id)`

**Why:** This enforces the security guardrail. If we don't know who is asking, we can't return claims. The error message tells developers what went wrong. Logging helps with debugging and auditing.

## Step 5: Read the CSV File
- [x] Import `csv` module at the top of the file
- [x] Import `Path` from `pathlib` at the top
- [x] Open `data/expense_claims.csv` using `Path(__file__).parent / "data" / "expense_claims.csv"`
- [x] Use `csv.DictReader` to read rows as dictionaries
- [x] Read all rows into a list

**Why:** DictReader automatically maps CSV columns to dictionary keys, making the data easy to work with. We use Path to construct the file path relative to the server.py file location, so it works regardless of where the server runs from.

## Step 6: Filter Claims by Employee
- [x] Filter the list to keep only rows where `row["employee_id"] == asker_id`
- [x] Store filtered claims in a variable

**Why:** This is the core privacy requirement - return only the asking employee's claims. By filtering on employee_id from the CSV against asker_id from the system, we ensure separation.

## Step 7: Sort Claims by Expense Date Descending
- [x] Sort the filtered claims using `sorted()` with a key function
- [x] Key: `lambda claim: claim["expense_date"]`
- [x] Set `reverse=True` for descending order (newest first)

**Why:** The requirement says "newest first". Sorting by expense_date in descending order puts the most recent expense at the top. The test verifies this order.

## Step 8: Convert Amount to Integer
- [x] In the sorted list, convert each claim's `"amount"` field from string to integer
- [x] Use list comprehension or loop to create new dictionaries with converted amounts

**Why:** The CSV stores amounts as strings ("1840"), but the requirements specify integer amounts. The test checks this.

## Step 9: Add Debug Logging
- [x] Log at DEBUG level: the asker_id, the number of claims found, and the claim_ids
- [x] Example: `logger.debug("Found %d claims for %s: %s", len(claims), asker_id, [c["claim_id"] for c in claims])`

**Why:** Per the student's request to "log everything", we provide detailed debug output showing who called the tool, how many results, and which specific claims. This goes to stderr, not stdout.

## Step 10: Return JSON
- [x] Use `json.dumps(claims, ensure_ascii=False)` to serialize the list to JSON
- [x] Return the JSON string

**Why:** MCP tools return strings. We use JSON encoding to send structured data back. The `ensure_ascii=False` allows proper Unicode handling (matching the pattern in search_handbook).

## Verification Before Moving to Code
- [ ] Confirm `mcp` is at version 1.30.0 in pyproject.toml (no changes needed)
- [ ] Confirm all imports needed: `csv`, `Path` from `pathlib`, `json` (already imported)
- [ ] Confirm the pattern matches `search_handbook`: decorator, docstring, context parameter, logging, JSON return

## Checklist Verification
- **Asker read with getattr():** ✓ Step 4 uses `asker_id_from(ctx)` which calls `getattr(ctx.request_context.meta, "asker_id", None)`
- **Pydantic model accepts no fields:** ✓ Step 1 creates empty `GetMyExpenseClaimsInput`
- **Tool description complete:** ✓ Step 3 describes return value, all fields with formats, and no input
- **Logs to stderr only:** ✓ Steps 4 and 9 use `logger.debug()`, never `print()`
- **MCP version 1.30.0:** ✓ Already pinned in pyproject.toml, no changes
