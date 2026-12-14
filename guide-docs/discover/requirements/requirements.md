# Requirements - Module 5: Signed Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that create and validate cryptographically signed Approve/Reject links for the manager, and record decisions with "first click wins" protection. A link cannot be forged or altered (HMAC-SHA256 signature), and only the first decision on a claim is recorded, even if two clicks arrive at the same moment (one guarded database UPDATE).

## Functional Requirements

### FR-1: Create a cryptographic signature
`sign(payload, key)` creates an HMAC-SHA256 signature of the payload string using the secret key, returned as 64 lowercase hexadecimal characters. The signature proves the payload hasn't been altered and was created by someone holding the key.

**How enforced:** Use Python's `hmac.HMAC(key, payload.encode('utf-8'), hashlib.sha256)` and return `.hexdigest()` (lowercase hex).

**Test:** `test_the_signature_is_hmac_sha256_in_hex` checks the exact signature for a known input, verifies different inputs produce different signatures, and confirms the output is 64 lowercase hex characters.

---

### FR-2: Create a signed token
`make_token(claim_id, decision, expires_at, key)` returns a token in the format `claim_id.decision.expires_at.signature`, where the signature is `sign()` of the first three parts joined by dots. Example: `EXP-0035.approve.1800172800.c4cc7040...` (64-character signature).

**How enforced:** Join the three parts with dots, call `sign()` on that string, and append the signature as the fourth part.

**Test:** `test_a_good_link_works` creates a token and checks it has the right format (three dots, starts with the claim ID).

---

### FR-3: Validate a token's form and signature
`check_token(token, key, now)` returns `(outcome, claim_id, decision)` where outcome is `"ok"`, `"invalid"` or `"expired"`. The token is invalid if:
- It doesn't have exactly four dot-separated parts
- The claim ID doesn't match `EXP-\d+` (EXP- followed by one or more digits)
- The decision is not exactly `"approve"` or `"reject"`
- The expiry is not a valid integer (1-12 digits)
- The signature is not exactly 64 lowercase hex characters
- The signature doesn't match what `sign()` produces for the first three parts

For invalid tokens, return `("invalid", "", "")`. For valid tokens, check if `now >= expires_at`; if so, return `("expired", claim_id, decision)`. Otherwise return `("ok", claim_id, decision)`.

**How enforced:** Parse the token into four parts, validate each part's format using the pattern from `approvals.py` (`EXP-\d+`, `approve|reject`, 1-12 digits, 64 hex chars), recompute the signature, and compare with `hmac.compare_digest()` (never `==`, to avoid timing attacks that could reveal partial signature matches).

**Test:** `test_a_changed_letter_is_refused` tries changing each part of the token and confirms all are invalid. `test_a_link_signed_with_another_key_is_refused` checks a token made with a different key is invalid. `test_a_badly_formed_token_is_refused` checks empty, too-few-parts, wrong decision, and nonsense tokens. `test_an_expired_link_is_refused` checks a token where `now >= expires_at` returns expired, and exactly at expiry counts as expired.

---

### FR-4: Record the first decision only
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to `"manager"`, but only if the claim's current status is `"manager_review"`. Return `True` if a row was updated (this click was first), `False` if not (the claim already had a different status). Use one UPDATE statement:

```sql
UPDATE claims 
SET status = ?, decided_by = 'manager' 
WHERE claim_id = ? AND status = 'manager_review'
```

The row count from `cursor.rowcount` is 1 if first click, 0 if already decided. Don't commit; the caller manages the transaction.

**How enforced:** The WHERE clause includes `status = 'manager_review'`, so the update only happens if the claim is still waiting. Two clicks at the same moment cannot both succeed because SQLite's transaction isolation ensures only one sees `status = 'manager_review'`.

**Test:** `test_the_first_click_records_the_decision` confirms the first call updates status and returns `True`. `test_a_second_click_changes_nothing` confirms the second call returns `False` and leaves status unchanged. `test_a_claim_that_is_not_waiting_is_never_changed` confirms a claim with status `"refused"` is not changed.

---

## Guardrails

### GR-1: Timing-safe signature comparison
Signatures must be compared with `hmac.compare_digest()`, never `==`. Using `==` would let an attacker measure how long the comparison takes: a mismatch on the first byte is faster than a mismatch on the last byte, revealing information about the correct signature one byte at a time.

**How enforced:** `check_token()` uses `hmac.compare_digest(computed_signature, provided_signature)` to compare the hex strings.

---

### GR-2: Atomic "first click wins"
The decision must be recorded in one guarded UPDATE, not a read-then-write. If two clicks arrive at the same moment and both read the status first, both would see `"manager_review"` and both would write, breaking "first click wins". A single UPDATE with `WHERE status = 'manager_review'` is atomic: SQLite's transaction isolation ensures only one click can match the WHERE clause.

**How enforced:** `record_decision()` uses one UPDATE statement with the status check in the WHERE clause, and returns whether a row was changed.

---

### GR-3: No commit in record_decision
`record_decision()` must not call `conn.commit()` or `conn.rollback()`. The caller (`approvals.py`) manages the transaction: it runs `BEGIN IMMEDIATE`, calls `record_decision()`, updates the `approval_requests` table, and then commits or rolls back. If `record_decision()` committed, the caller couldn't add the approval_requests update to the same transaction.

**How enforced:** `record_decision()` runs only the UPDATE and returns; no commit, rollback, or BEGIN.

---

## How Requirements Will Be Tested

1. **Unit tests in `tests/test_module5.py` (locked)**: 11 tests covering signature format, token creation, every kind of invalid token, expiry edge cases (exactly at expiry time), and "first click wins" with concurrent attempts. All must pass.

2. **Full test suite with `uv run pytest`**: All earlier modules' tests still pass, confirming we didn't break existing code.

3. **End-to-end test through the CLI**: `uv run approvals.py list` shows a waiting claim with Approve and Reject links. `uv run approvals.py decide "<approve link>"` prints "Decision recorded: approved", and running it again prints "Decision already recorded", confirming the link is validated and only the first click records.

4. **Code quality with `uv run check.py`**: Linting and formatting rules pass.
