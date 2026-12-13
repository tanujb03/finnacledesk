# Module 3a Requirements: Employee Expense Claims Tool

## Goal
Add a secure MCP tool `get_my_expense_claims` to the FinnacleDesk server that returns an employee's own expense claims. The tool enforces data privacy: employees can only see their own claims, never anyone else's.

## Functional Requirements

### FR1: Return Employee's Own Claims
The tool returns all expense claims belonging to the employee who is asking, reading from `data/expense_claims.csv`. Each claim is returned as a JSON object with these fields:
- `claim_id` (string, e.g., "EXP-0031")
- `employee_id` (string, e.g., "E012")
- `expense_date` (string, YYYY-MM-DD format, e.g., "2026-12-02")
- `vendor` (string, e.g., "Cafe Aroma")
- `category` (string, e.g., "meal")
- `amount` (integer, rupees, e.g., 1840)
- `status` (string, e.g., "approved", "pending")
- `decided_by` (string, approver ID or empty)
- `submitted_on` (string, YYYY-MM-DD format)

**Test:** `test_each_claim_has_the_described_fields` verifies all fields are present with correct formats.

### FR2: Sort Claims Newest First
Claims are sorted by `expense_date` in descending order (most recent expense first).

**Test:** `test_claims_come_newest_first` calls the tool as E012 and verifies the order is [EXP-0031, EXP-0027].

### FR3: Handle Employees with No Claims
If the employee has no claims in the CSV, or the employee_id doesn't exist, return an empty list `[]`.

**Test:** `test_an_unknown_employee_gets_no_claims` calls the tool as E999 and expects an empty list.

### FR4: Tool Takes No Input
The tool accepts no arguments at all. A Pydantic model with no fields validates the (empty) input schema. The AI model has no way to specify whose claims to retrieve.

**Test:** `test_the_tool_takes_no_inputs` reads the tool's input schema and verifies it has no properties.

## Guardrails: Privacy and Security

### GR1: Asker Identity from System Only
The tool reads who is asking from `ctx.request_context.meta.asker_id`, which the desk's `mcp_runtime.py` sets. This value comes from the system (the desk's authentication layer), never from the AI model.

**How enforced:** The tool uses `getattr(ctx.request_context.meta, "asker_id", None)` and has no input parameters. The model writes tool arguments but can't influence whose claims are returned.

**Test:** `test_an_employee_sees_only_their_own_claims` calls as E017 and verifies only EXP-0033 (E017's claim) is returned, not claims from E012, E013, or others.

### GR2: Reject Calls Without Asker
If `asker_id` is missing from request metadata (None), the tool raises a `ValueError` with message "No asker_id in request metadata". The call must never succeed without knowing who is asking.

**How enforced:** Check `asker_id` at the start of the tool function and raise before reading the CSV.

**Test:** `test_a_call_with_no_asker_is_refused` calls the tool without setting `meta` and verifies it returns `isError=True` with a message mentioning "asker".

### GR3: MCP Protocol Integrity
The tool logs only to stderr using Python's `logging` module. Nothing prints to stdout, which would corrupt the MCP JSON-RPC protocol and break the connection between server and desk.

**How enforced:** Use `logger.debug()` and `logger.info()` (configured to stderr), never `print()`.

**Test:** Manual verification during tool development. If stdout is used, the MCP server crashes or hangs.

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module3a.py`** (locked, must not change):
   - Tool exists in MCP server
   - Returns only the asker's claims
   - Sorts correctly (newest first)
   - Has all described fields
   - Takes no inputs
   - Rejects calls without asker
   - Returns empty list for unknown employees

2. **Manual check with `tools_check.py`**:
   - As E017: returns only EXP-0033
   - As E012: returns only EXP-0031 and EXP-0027

3. **Integration check with `check.py`**: Verifies the full desk still works after adding this tool.

## Out of Scope
- Building the agent that decides when to call this tool (Module 3b)
- Using the tool from the chat page (not until 3b)
- Database storage (CSV is sufficient for this learning module)
- Authentication/authorization logic (the desk handles this; the tool trusts `asker_id`)
