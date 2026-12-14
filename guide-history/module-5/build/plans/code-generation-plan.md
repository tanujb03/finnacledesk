# Code Generation Plan - Module 5

## File: `links.py`

### Step 1: Implement `sign(payload, key)`
- [x] Import `hmac` and `hashlib` at the top of the file
- [x] Create HMAC object: `hmac.HMAC(key, payload.encode('utf-8'), hashlib.sha256)`
- [x] Return the hexdigest (lowercase hex): `.hexdigest()`
- [x] Verify: should return 64 lowercase hex characters

### Step 2: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Join the first three parts with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` with that string and the key
- [x] Append the signature as the fourth part: `f"{payload}.{signature}"`
- [x] Return the complete token

### Step 3: Implement `check_token(token, key, now)`
- [x] Import `re` at the top of the file for pattern matching
- [x] Define the token pattern: `r"^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$"`
- [x] Try to match the pattern; if no match, return `("invalid", "", "")`
- [x] Extract the four parts from the match groups: `claim_id`, `decision`, `expires_at_str`, `provided_signature`
- [x] Parse `expires_at_str` to int (should always succeed after regex validates it's 1-12 digits)
- [x] Reconstruct the payload: `f"{claim_id}.{decision}.{expires_at_str}"`
- [x] Compute the expected signature: `sign(payload, key)`
- [x] Compare signatures with `hmac.compare_digest(computed_signature, provided_signature)`
- [x] If signatures don't match, return `("invalid", "", "")`
- [x] Check expiry: if `now >= expires_at`, return `("expired", claim_id, decision)`
- [x] Otherwise return `("ok", claim_id, decision)`

### Step 4: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Parameters: `(new_status, claim_id)`
- [x] Get the row count from `cursor.rowcount`
- [x] Return `True` if rowcount is 1, `False` otherwise
- [x] Do not call `commit()` or `rollback()`

### Verification after all steps
- [x] Run `uv run pytest tests/test_module5.py` - all tests pass
- [x] Run `uv run pytest` - all tests including earlier modules pass
- [x] Run `uv run check.py` - linting and formatting pass
