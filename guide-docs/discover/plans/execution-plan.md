# Execution Plan - Module 4

## Overview
Implement the `decide_claim()` function in `claim_rules.py` with the three financial rules (FIN-001 meal limit, FIN-003 deadline, FIN-008 duplicate). This is one unit of work: a single pure function with no dependencies on other files.

## Files to Change

### 1. `claim_rules.py`
**What:** Replace the `raise NotImplementedError` in `decide_claim()` with the implementation of the three rules.

**Why:** This is the only deliverable for Module 4. The function signature, docstring, and surrounding code are already correct.

**How:** 
- Parse the expense_date string to a date object
- Check FIN-001: compare amount against the grade's meal limit
- Check FIN-003: calculate days between expense_date and today
- Check FIN-008: build a set of (normalized_vendor, date) pairs from earlier_claims, check if current claim is in it
- Build the three check dicts with rule_id, name, checked description, and passed boolean
- Determine decision and decided_by based on which checks passed
- Return the result dict

## Tests to Write
No new test files. The locked tests in `tests/test_module4.py` are the specification. If I want additional tests (edge cases not in the locked file), I'll add them in a new file `tests/test_module4_extra.py`, but the locked tests are sufficient.

## Tests to Run
1. `uv run pytest tests/test_module4.py` - the 11 locked tests for decide_claim
2. `uv run pytest` - all tests including earlier modules
3. `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` - end-to-end CLI test
4. `uv run check.py` - linting and formatting

## What We Will NOT Do
- Change any other files (`claim_decision.py`, `claims_store.py`, the test file, etc. are all given and work)
- Add database queries, file reads, AI calls, or system clock access inside `decide_claim()`
- Add validation of input types (the caller provides correct types; this is an internal function)
- Add logging (this is a pure function; logging would be a side effect)
- Optimize beyond the required set-based duplicate check (the requirements already specify the efficient approach)
- Add extra features like partial approval, warnings, or tiered limits (scope is the three rules only)

## Dependencies
None. The function uses only the Python standard library (`datetime` module for date parsing and comparison, built-in `set` for the duplicate check).

## Risks and Mitigations
**Risk:** Vendor normalization might not match the test's expectation exactly (e.g., Unicode spaces, tabs).
**Mitigation:** Follow the test case exactly: `"Cafe  Aroma "` (double space, trailing space) must match `"CAFE AROMA"`. Use lowercase, strip, and regex `\s+` to collapse all whitespace runs.

**Risk:** The "duplicate wins over deadline" logic might be unclear in the code.
**Mitigation:** Comment the decision logic clearly, explaining that if both FIN-003 and FIN-008 fail, FIN-008 is returned as decided_by.
