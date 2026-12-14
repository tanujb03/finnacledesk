# Requirements Verification Questions - Module 5

Please answer the questions below. Each has options A-D and an "Other" option. I've marked my recommendation with ✓ and explained why in one sentence.

---

## Question 1: Signature algorithm details

The task says to use HMAC-SHA256. The token format shows the signature as 64 hexadecimal characters. Should the signature use:

A. HMAC-SHA256, output as 64 lowercase hex characters ✓  
B. HMAC-SHA256, output as 64 uppercase hex characters  
C. HMAC-SHA256, output as base64 (not hex)  
D. HMAC-SHA512, output as 128 hex characters  
E. Other (please describe):

**Recommendation:** A  
**Why:** The test file `test_module5.py` shows the expected signature is lowercase hex (`c4cc7040...`), and SHA256 produces 32 bytes = 64 hex characters.

[Answer]:A

---

## Question 2: Token validation for bad claim ID format

A token's claim ID must look like `EXP-0035` (the format from the existing database). If a token has a claim ID in a different format (e.g., `CLAIM-123` or `12345`), should `check_token()`:

A. Return `("invalid", "", "")` ✓  
B. Return `("ok", claim_id, decision)` and let the database reject it later  
C. Return `("expired", claim_id, decision)`  
D. Raise an exception  
E. Other (please describe):

**Recommendation:** A  
**Why:** The docstring says "wrong form" means invalid, and claim IDs in this system follow the EXP-NNNN pattern.

[Answer]:E -> The docstring is correct (dont alter it) except at the point:The number of digitsis not fixed as 4 after E,check the codebase to find out the actual enforced size we are using.

---

## Question 3: Token validation for badly formed expiry

If the expiry part of the token is not a valid integer (e.g., `abc` or `1.5` or empty), should `check_token()`:

A. Return `("invalid", "", "")` ✓  
B. Treat it as expired  
C. Raise an exception  
D. Parse what we can and use 0 for the rest  
E. Other (please describe):

**Recommendation:** A  
**Why:** The docstring lists "wrong form" as a reason for invalid, and a non-integer expiry is malformed.

[Answer]:A

---

## Question 4: Handling exactly at expiry time

If `now` equals `expires_at` (the link reaches its expiry at the exact second), should the link be:

A. Treated as expired ✓  
B. Treated as still valid  
C. Either is fine, as long as it's consistent  
D. Depends on the signature  
E. Other (please describe):

**Recommendation:** A  
**Why:** The test file explicitly checks `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning exactly at expiry counts as expired.

[Answer]:A

---

## Question 5: What record_decision returns when the claim status is not 'manager_review'

If `record_decision()` is called on a claim that already has status `"approved"` or `"refused"` (not `"manager_review"`), it should:

A. Return `False` and change nothing ✓  
B. Return `True` and overwrite the status anyway  
C. Raise an exception  
D. Return `False` and log a warning  
E. Other (please describe):

**Recommendation:** A  
**Why:** The test `test_a_claim_that_is_not_waiting_is_never_changed` confirms this: when status is `"refused"`, `record_decision()` returns `False` and status stays `"refused"`.

[Answer]:A

---

## Question 6: Transaction and commit behavior in record_decision

The rules say `record_decision()` doesn't commit, and `approvals.py` manages the transaction. Should `record_decision()`:

A. Run the UPDATE and return the result; no commit, no rollback ✓  
B. Run the UPDATE inside `BEGIN...COMMIT`  
C. Run the UPDATE and call `conn.commit()`  
D. Only prepare the UPDATE statement but not execute it  
E. Other (please describe):

**Recommendation:** A  
**Why:** The docstring says "Don't commit: approvals.py runs this inside its own transaction," so we execute the UPDATE but leave transaction control to the caller.

[Answer]:A

---

## Assumptions

1. The claim ID format is `EXP-` followed by digits (the pattern used throughout the project).
2. The decision string is exactly `"approve"` or `"reject"` (lowercase), as shown in the test file and `approvals.py`.
3. The expiry timestamp is a Unix timestamp (seconds since 1970-01-01 UTC), as shown in the test file using values like `1_800_000_000`.
4. The signature key is exactly 32 bytes, as shown in the test (`KEY = b"k" * 32`).
5. `record_decision()` is always called within a transaction managed by the caller (as `approvals.py` does with `BEGIN IMMEDIATE...COMMIT/ROLLBACK`).

Please fill in your answers above, and I'll write the requirements document.
