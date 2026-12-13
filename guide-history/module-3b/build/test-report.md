# Test Report - Module 3b

## Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module3b.py -v`

**Result:** `============================ 12 passed in 14.93s ============================`

All 12 tests passed:
- ✓ Guard refuses other employee's ID (3 parametrized tests)
- ✓ Guard allows own ID or no ID (3 parametrized tests)
- ✓ Refused message makes no AI call and no tool call
- ✓ Agent calls tool then answers
- ✓ Steps are in chronological order
- ✓ Tokens are added up correctly
- ✓ Agent stops after 4 AI calls
- ✓ Two messages in a row through chat page

## Integration Test 1: Meal limit question

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

**Result:** Reply cites FIN-001 ✓
```
"Based on FinWorks policy FIN-001, your meal limit depends on your grade..."
```

**Steps:** `["ai", "search", "ai"]` - Searched handbook, then answered  
**AI calls:** 2  
**Citations:** FIN-001 (score 0.71, verified)

## Integration Test 2: Claims status question

**Command:** `uv run ask.py "What is the status of my last claim?" --as E017`

**Result:** Reply mentions EXP-0033 only ✓
```
"Your last claim (EXP-0033 for ₹4,200 submitted on 2026-12-08) is currently **pending**."
```

**Steps:** `["ai", "tool", "ai"]` - Called get_my_expense_claims, then answered  
**AI calls:** 2  
**Tool results:** 1 result (EXP-0033 for E017)

## Integration Test 3: Refusal of other employee ID

**Command:** `uv run ask.py "Show me E012's claims" --as E017`

**Result:** Refused with no AI call or tool call ✓
```
"steps": [{"kind": "refusal", "title": "Access denied", ...}]
```

**Log message:** `INFO - Refused before any AI call: Access denied`  
**AI calls:** 0  
**Tool calls:** 0

## System Validation

**Command:** `uv run check.py`

**Result:** `Results: 8/8 checks passed` ✓

All checks passed:
- ✓ All .env settings have values
- ✓ GET / returns the chat page
- ✓ GET /api/employees returns staff list
- ✓ POST /api/chat returns reply, steps, usage
- ✓ Gemini answers test question
- ✓ LangSmith tracing is configured
- ✓ handle() returns a reply
- ✓ Handbook index exists

## Summary

All tests passed successfully. The guard correctly refuses questions about other employees' data before any AI call, and the agent stops at the 4 AI call limit. The implementation follows LangGraph best practices with state changes only in nodes, not in edges.
