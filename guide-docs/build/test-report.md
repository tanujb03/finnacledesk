# Module 3a: Test Report

## Code Implementation Complete
All 10 steps from the code generation plan have been completed and checked off.

## Test Results

### 1. Unit Tests: `uv run pytest tests/test_module3a.py`
**Status:** ✅ PASS

**Output:**
```
.......                                                                [100%]
7 passed in 16.15s
```

All 7 tests in the locked test file passed:
- `test_the_tool_exists` - Tool is registered in MCP server
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims sorted correctly (EXP-0031, EXP-0027)
- `test_each_claim_has_the_described_fields` - All 9 fields present with correct types
- `test_the_tool_takes_no_inputs` - Input schema has no properties
- `test_a_call_with_no_asker_is_refused` - Returns error when asker_id missing
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

### 2. Manual Check: `uv run tools_check.py --as E017`
**Status:** ✅ PASS

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Verification:** E017 sees only their own claim (EXP-0033). No claims from other employees (E012, E013, E014, E016, E033) are visible. Privacy guardrail working correctly.

### 3. Manual Check: `uv run tools_check.py --as E012`
**Status:** ✅ PASS

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Verification:** E012 sees only their two claims. Correctly sorted by expense_date descending (2026-12-02 before 2026-11-20). All fields present with correct types (amount as integer, dates in YYYY-MM-DD format).

### 4. Integration Check: `uv run check.py`
**Status:** ✅ PASS

**Output:**
```
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

All integration checks passed:
- PASS: All .env settings have values
- PASS: GET / returns the chat page
- PASS: GET /api/employees returns staff list
- PASS: POST /api/chat returns reply, steps, usage
- PASS: Gemini answers test question
- PASS: LangSmith tracing is configured
- PASS: handle() returns a reply
- PASS: Handbook index exists

The desk remains fully functional after adding the new tool.

## Implementation Notes

### Issue Fixed During Testing
**Problem:** Initial path `Path(__file__).parent / "data" / "expense_claims.csv"` looked for CSV inside `finnacle_mcp_server/data/` but the file is at project root in `data/`.

**Solution:** Changed path to `Path(__file__).parent.parent / "data" / "expense_claims.csv"` to go up one level from server.py.

### Security Verification
- Tool has no input parameters (empty Pydantic model)
- Asker ID read from system metadata via `asker_id_from(ctx)`
- Tool raises `ValueError` when asker_id is None
- Filtering ensures employees see only their own claims
- Logging goes to stderr only (never stdout)

### Code Quality
- Follows the pattern of `search_handbook` tool
- Comprehensive docstring for AI model consumption
- Debug logging includes asker, count, and claim IDs
- CSV read on every call (stateless, simple)
- All requirements and guardrails implemented
