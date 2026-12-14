# Code Generation Plan - Module 4

## Implementation Steps

### Step 1: Import and setup
- [x] Import `re` for whitespace normalization in vendor comparison
- [x] Remove the `raise NotImplementedError` line

### Step 2: Parse and prepare data
- [x] Parse `claim["expense_date"]` from string to `datetime.date` using `date.fromisoformat()`
- [x] Extract `claim["amount"]`, `claim["vendor"]`, `claim["grade"]` into local variables for readability
- [x] Create a helper function `normalize_vendor(vendor: str) -> str` that lowercases, strips, and collapses whitespace runs to one space using `re.sub(r'\s+', ' ', vendor.strip().lower())`

### Step 3: Build the duplicate detection set
- [x] Build a set of `(normalized_vendor, expense_date)` tuples from `earlier_claims`
- [x] Iterate through `earlier_claims`, normalize each vendor, and add `(normalized_vendor, claim["expense_date"])` to the set
- [x] This set is built once before any checks, making each duplicate lookup O(1)

### Step 4: Check FIN-001 (meal limit)
- [x] Look up `rules["meal_limit"].get(grade)` to get the limit for this grade
- [x] If the grade is not in the dict (or grade is empty), the limit is `None`
- [x] Compare `amount <= limit` if limit exists, otherwise it fails (no known limit)
- [x] Build the check dict with `rule_id="FIN-001"`, `name="Meal expense within limit for grade"`, `checked="..."` (describing amount, limit, grade), `passed=True/False`

### Step 5: Check FIN-003 (deadline)
- [x] Calculate `age_days = (today - expense_date).days`
- [x] The check passes if `age_days <= rules["max_age_days"]`
- [x] Build the check dict with `rule_id="FIN-003"`, `name="Expense within deadline"`, `checked="..."` (describing expense_date, age, max_age), `passed=True/False`

### Step 6: Check FIN-008 (duplicate)
- [x] Normalize the current claim's vendor
- [x] Look up `(normalized_vendor, claim["expense_date"])` in the duplicate set
- [x] The check passes if the tuple is NOT in the set (not a duplicate)
- [x] Build the check dict with `rule_id="FIN-008"`, `name="No duplicate claim"`, `checked="..."` (describing vendor, date, whether found), `passed=True/False`

### Step 7: Determine the decision and decided_by
- [x] Collect the three check results
- [x] If all three passed: `decision="approved"`, `decided_by="AUTO-001"`
- [x] If FIN-008 failed (duplicate): `decision="refused"`, `decided_by="FIN-008"` (duplicate wins even if FIN-003 also failed)
- [x] Else if FIN-003 failed (deadline): `decision="refused"`, `decided_by="FIN-003"`
- [x] Else (FIN-001 failed or no known limit): `decision="manager_review"`, `decided_by=""`
- [x] Add a comment explaining that duplicate takes priority over deadline when both fail

### Step 8: Return the result
- [x] Return `{"decision": decision, "decided_by": decided_by, "checks": [check1, check2, check3]}`
- [x] The checks list is in order: FIN-001, FIN-003, FIN-008

## Verification After Implementation
- [x] Read the implemented code to confirm it matches the plan
- [x] Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass
- [x] Run `uv run pytest` and verify all tests (including earlier modules) pass
- [x] Run the end-to-end CLI test with RC-14 and verify "Approved automatically (AUTO-001)"
- [x] Run `uv run check.py` and verify all checks pass
