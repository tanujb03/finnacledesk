# Execution Plan - Module 5

## Goal
Fill in the four functions in `links.py` to create and validate signed approval links and enforce "first click wins" when recording manager decisions.

## Files to Change

### 1. `links.py`
Fill in the four stub functions (currently raising `NotImplementedError`):

- `sign(payload, key)` - Create HMAC-SHA256 signature as 64 lowercase hex characters
- `make_token(claim_id, decision, expires_at, key)` - Build the four-part token with signature
- `check_token(token, key, now)` - Validate token form, signature, and expiry
- `record_decision(conn, claim_id, new_status)` - Update claim status with guarded WHERE clause

This is the only file that will change. No new files will be added.

## Implementation Order

1. **`sign()`** - The foundation: create HMAC-SHA256 signatures using `hmac` and `hashlib` modules
2. **`make_token()`** - Build on `sign()`: join three parts, sign them, append the signature
3. **`check_token()`** - The validator: parse the token, validate each part's format, recompute and compare signatures with `hmac.compare_digest()`, check expiry
4. **`record_decision()`** - The database operation: one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`, return whether a row was updated

## Tests

All tests are already written in `tests/test_module5.py` (locked, we won't change it). The tests cover:

- Signature format and correctness
- Token creation and format
- Every type of invalid token (wrong form, changed characters, wrong key)
- Expiry edge cases (expired links, exactly at expiry time)
- "First click wins" (first call records, second returns False, claims not in manager_review are never changed)

After implementing, we'll run:
1. `uv run pytest tests/test_module5.py` - Module 5 tests
2. `uv run pytest` - All tests including earlier modules
3. `uv run approvals.py list` - See a waiting claim with links
4. `uv run approvals.py decide "<link>"` - Record decision, verify second click does nothing
5. `uv run check.py` - Code quality checks

## What We Will Not Do

- Not changing any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Not adding new test files (the locked tests are complete)
- Not modifying the database schema or any other modules
- Not adding logging, error messages, or UI changes (the given files handle that)
- Not implementing token storage or expiry tracking (that's already in `approvals.py`)

## Unit of Work

This is one unit of work: four small functions in one file, all implementing the same feature (signed approval links). The functions are tightly coupled: `make_token()` calls `sign()`, `check_token()` calls `sign()` to validate, and `record_decision()` enforces the "first click wins" guarantee that makes the signed links meaningful (a valid link can only be used once).

Total scope: approximately 40-50 lines of implementation code across four functions.
