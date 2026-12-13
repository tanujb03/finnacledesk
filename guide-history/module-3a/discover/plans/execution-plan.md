# Module 3a Execution Plan

## Files to Change

### 1. `finnacle_mcp_server/server.py` (modify)
Add the `get_my_expense_claims` tool after the existing `search_handbook` tool. This is the only application file that changes in this module.

**What will be added:**
- Empty Pydantic input model `GetMyExpenseClaimsInput` (no fields)
- Tool function `get_my_expense_claims()` with Context parameter
- Tool decorator `@mcp.tool()`
- Logic to: read asker_id, validate it exists, read CSV, filter by employee_id, sort by expense_date descending, return JSON

**Location:** After line 48 (after the `search_handbook` function), before the end of the file.

## Work Units

### Unit 1: Add the Claims Tool
**Estimated effort:** One focused session, ~20 minutes

**Steps:**
1. Create the empty input model `GetMyExpenseClaimsInput(BaseModel)` with no fields
2. Define the `get_my_expense_claims` function with `@mcp.tool()` decorator
3. Write the tool's docstring for the AI model (what it returns, field formats, no input needed)
4. Read and validate `asker_id` from context metadata
5. Read `data/expense_claims.csv` using Python's `csv.DictReader`
6. Filter rows where `employee_id` matches `asker_id`
7. Sort filtered claims by `expense_date` in descending order
8. Add debug logging (tool called by whom, how many claims found, claim IDs)
9. Return the sorted claims as JSON string

**Dependencies:** None - this is the only change needed

## Tests to Write

No new test files. The existing `tests/test_module3a.py` is locked and comprehensive:
- Tool existence
- Privacy (only own claims)
- Sorting
- Field presence
- No inputs
- Missing asker rejection
- Unknown employee handling

## Tests to Run

1. `uv run pytest tests/test_module3a.py` - all tests must pass
2. `uv run tools_check.py --as E017` - manual verification for E017
3. `uv run tools_check.py --as E012` - manual verification for E012  
4. `uv run check.py` - integration check that the desk still works

## What We Will NOT Do

- Change any given files (`mcp_runtime.py`, `tests/test_module3a.py`, CSV data files)
- Add caching or database logic (read CSV fresh each call)
- Build the agent that decides when to call this tool (Module 3b)
- Make the tool usable from the chat page yet (requires Module 3b)
- Add authentication logic (trust the `asker_id` from system)
- Validate CSV data integrity (assume synthetic data is clean)
- Add other tools or modify the existing `search_handbook` tool

## Risk Mitigation

**Risk:** Logging to stdout instead of stderr breaks the MCP connection
**Mitigation:** Use `logger.debug()` and `logger.info()` exclusively; never use `print()`

**Risk:** Sorting by wrong field fails the test
**Mitigation:** Sort by `expense_date` as specified in requirements (confirmed with test data)

**Risk:** Tool accepts input parameters, allowing model to bypass security
**Mitigation:** Use empty Pydantic model; verify with test `test_the_tool_takes_no_inputs`
